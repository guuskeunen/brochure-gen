"""Turn a BrochureRequest into brochure HTML (for the live preview) and a PDF."""

import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote_plus

from jinja2 import Environment, FileSystemLoader, select_autoescape

from src.config import DEBUG_HTML_PATH, PAGE_HEIGHT, PAGE_WIDTH
from src.icons import amenity_icon, get_icon, select_top_amenities
from src.image_sorter import sort_images_by_quality
from src.image_utils import (
    FLOOR_PLAN_QUALITY,
    GALLERY_QUALITY,
    HEADSHOT_QUALITY,
    HERO_QUALITY,
    LOGO_QUALITY,
    prepare_image,
)
from src.map_utils import get_google_maps_link, get_map_image
from src.shared_models import BrochureRequest

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

_env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html", "j2"]),
    trim_blocks=True,
    lstrip_blocks=True,
)
_env.globals["get_icon"] = get_icon
_env.globals["amenity_icon"] = amenity_icon

HEX_COLOR = re.compile(r"^#?[0-9a-fA-F]{6}$")
GALLERY_SIZE = 3  # page 2: one large + two small
EXTRA_GALLERY_SIZE = 2  # page 3, next to the floor plan / payment plan


# ------------------------------------------------------------------ colours


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _luminance(hex_color: str) -> float:
    def channel(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _mix(hex_color: str, other: str, amount: float) -> str:
    a, b = _rgb(hex_color), _rgb(other)
    return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in zip(a, b))


def palette(brand: str) -> dict[str, str]:
    brand = brand if HEX_COLOR.match(brand or "") else "#1F3A5F"
    brand = "#" + brand.lstrip("#").lower()
    light = _luminance(brand) > 0.45
    return {
        "brand": brand,
        "on_brand": "#111111" if light else "#ffffff",
        # brand colour that stays readable on white (darkened for very light brands)
        "brand_text": _mix(brand, "#000000", 0.45) if light else brand,
        "brand_tint": _mix(brand, "#ffffff", 0.92),
        "brand_soft": _mix(brand, "#ffffff", 0.75),
    }


def font_url(*families: str) -> str:
    params = "&".join(
        f"family={quote_plus(f)}:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400"
        for f in dict.fromkeys(families)
        if f
    )
    return f"https://fonts.googleapis.com/css2?{params}&display=swap"


# ------------------------------------------------------------------ context


def _pick_images(req: BrochureRequest) -> tuple[str | None, list[str]]:
    """(hero source, ordered gallery sources), best looking first."""
    sources = [s for s in req.listing.image_urls if s]
    hero = req.options.hero_image_url if req.options.hero_image_url in sources else None
    ranked = sort_images_by_quality(sources)
    if hero is None and ranked:
        hero = ranked[0]
    return hero, [s for s in ranked if s != hero]


def build_context(req: BrochureRequest) -> dict:
    started = time.perf_counter()
    listing, contact, options = req.listing, req.contact, req.options
    colors = palette(options.brand_color)

    hero_src, gallery_srcs = _pick_images(req)
    gallery_srcs = gallery_srcs[: GALLERY_SIZE + EXTRA_GALLERY_SIZE]

    floor_plan_src = listing.floor_plan_url if options.show_floor_plan else None

    # Download + compress everything in parallel; results are disk cached.
    jobs = {
        "hero": (hero_src, HERO_QUALITY, {}),
        "floor_plan": (floor_plan_src, FLOOR_PLAN_QUALITY, {}),
        "headshot": (contact.headshot, HEADSHOT_QUALITY, {"max_width": 400}),
        "logo": (contact.agency_logo, LOGO_QUALITY, {"max_width": 480, "keep_alpha": True}),
    }
    for i, src in enumerate(gallery_srcs):
        jobs[f"gallery_{i}"] = (src, GALLERY_QUALITY, {"max_width": 900})

    coords = listing.location.coordinates
    has_coords = bool(options.show_map and coords and coords.lat is not None and coords.lng is not None)

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {k: pool.submit(prepare_image, src, q, **kw) for k, (src, q, kw) in jobs.items()}
        map_future = pool.submit(get_map_image, coords.lat, coords.lng, colors["brand"]) if has_coords else None
        images = {k: f.result() for k, f in futures.items()}
        map_result = map_future.result() if map_future else None

    gallery = [images[f"gallery_{i}"] for i in range(len(gallery_srcs)) if images[f"gallery_{i}"]]

    website = (contact.agency_website or "").strip()
    if website and not website.startswith(("http://", "https://")):
        website = "https://" + website

    details = listing.details
    facts = [
        ("mdi:bed-outline", "Bedrooms", details.bedrooms and ("Studio" if details.bedrooms == "Studio" else f"{details.bedrooms} Bed")),
        ("mdi:shower-head", "Bathrooms", details.bathrooms and f"{details.bathrooms} Bath"),
        ("mdi:vector-square", "Size", details.area),
        ("mdi:key-outline", "Handover", details.completion_date),
    ]
    facts = [(icon, label, value) for icon, label, value in facts if value]

    payment_plan = listing.payment_plan if options.show_payment_plan else []
    plans_page = bool(images["floor_plan"] or payment_plan)

    context = {
        "page_width": PAGE_WIDTH,
        "page_height": PAGE_HEIGHT,
        "colors": colors,
        "font_url": font_url(options.font_name, options.body_font_name),
        "display_font": options.font_name,
        "body_font": options.body_font_name,
        "title": listing.title,
        "tagline": options.tagline if options.tagline is not None else (listing.location.name or ""),
        "price": listing.price,
        "property_type": details.property_type,
        "description": listing.description,
        "facts": facts,
        "amenities": select_top_amenities(listing.features),
        "distances": listing.distances[:5],
        "payment_plan": payment_plan[:6],
        "hero": images["hero"],
        "gallery": gallery[:GALLERY_SIZE],
        "extra_gallery": gallery[GALLERY_SIZE:],
        "floor_plan": images["floor_plan"],
        "map_image": map_result[0] if map_result else None,
        "map_attribution": map_result[1] if map_result else None,
        "maps_link": get_google_maps_link(coords.lat, coords.lng) if has_coords else None,
        "location_name": listing.location.name,
        "contact": contact,
        "headshot": images["headshot"],
        "logo": images["logo"],
        "agency_website": website,
        "agency_website_label": re.sub(r"^https?://(www\.)?", "", website).rstrip("/"),
        "cta_text": options.cta_text,
        "watermark": options.watermark,
        "feature_agent": options.feature_agent,
        "plans_page": plans_page,
    }
    print(f"🧱 Brochure context ready in {time.perf_counter() - started:.1f}s")
    return context


def render_html(req: BrochureRequest) -> str:
    html = _env.get_template("brochure.html.j2").render(**build_context(req))
    if DEBUG_HTML_PATH:
        Path(DEBUG_HTML_PATH).write_text(html, encoding="utf-8")
    return html


# ------------------------------------------------------------------ pdf


def render_pdf(html: str) -> bytes:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        try:
            page = browser.new_page(viewport={"width": PAGE_WIDTH, "height": PAGE_HEIGHT})
            page.set_content(html, wait_until="networkidle", timeout=60_000)
            page.evaluate("document.fonts.ready")
            return page.pdf(
                width=f"{PAGE_WIDTH}px",
                height=f"{PAGE_HEIGHT}px",
                print_background=True,
                margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
                prefer_css_page_size=True,
            )
        finally:
            browser.close()
