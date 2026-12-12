"""Inline SVG icons (Material Design Icons via Iconify), cached in src/assets/icons."""

from functools import lru_cache
from pathlib import Path

import requests
from markupsafe import Markup

from src.config import HTTP_USER_AGENT

ICON_DIR = Path(__file__).resolve().parent / "assets" / "icons"
ICON_DIR.mkdir(parents=True, exist_ok=True)

# Keyword (matched inside the lower-cased amenity) -> icon. First match wins.
AMENITY_ICONS: list[tuple[str, str]] = [
    ("kids", "mdi:teddy-bear"),
    ("child", "mdi:teddy-bear"),
    ("play", "mdi:teddy-bear"),
    ("pool", "mdi:pool"),
    ("swim", "mdi:pool"),
    ("gym", "mdi:dumbbell"),
    ("fitness", "mdi:dumbbell"),
    ("yoga", "mdi:yoga"),
    ("meditation", "mdi:yoga"),
    ("jogging", "mdi:run"),
    ("running", "mdi:run"),
    ("track", "mdi:run"),
    ("sauna", "mdi:hot-tub"),
    ("steam", "mdi:hot-tub"),
    ("spa", "mdi:spa"),
    ("jacuzzi", "mdi:hot-tub"),
    ("cinema", "mdi:movie-open"),
    ("game", "mdi:billiards"),
    ("sport", "mdi:tennis"),
    ("tennis", "mdi:tennis"),
    ("padel", "mdi:tennis"),
    ("basketball", "mdi:basketball"),
    ("balcony", "mdi:balcony"),
    ("terrace", "mdi:balcony"),
    ("view", "mdi:image-filter-hdr"),
    ("sea", "mdi:waves"),
    ("beach", "mdi:beach"),
    ("cctv", "mdi:cctv"),
    ("security", "mdi:shield-lock-outline"),
    ("concierge", "mdi:room-service-outline"),
    ("reception", "mdi:room-service-outline"),
    ("lobby", "mdi:door-open"),
    ("parking", "mdi:car"),
    ("garage", "mdi:car"),
    ("air", "mdi:air-conditioner"),
    ("bbq", "mdi:grill"),
    ("barbe", "mdi:grill"),
    ("garden", "mdi:flower-outline"),
    ("landscap", "mdi:flower-outline"),
    ("park", "mdi:tree-outline"),
    ("lounge", "mdi:sofa-outline"),
    ("clubhouse", "mdi:home-group"),
    ("furnish", "mdi:sofa-outline"),
    ("kitchen", "mdi:countertop-outline"),
    ("smart", "mdi:home-automation"),
    ("elevator", "mdi:elevator-passenger-outline"),
    ("lift", "mdi:elevator-passenger-outline"),
    ("pet", "mdi:paw"),
    ("maid", "mdi:account-outline"),
    ("storage", "mdi:archive-outline"),
    ("laundry", "mdi:washing-machine"),
    ("wifi", "mdi:wifi"),
    ("internet", "mdi:wifi"),
]
DEFAULT_AMENITY_ICON = "mdi:check-circle-outline"

PRIORITY = ["pool", "beach", "sea", "view", "gym", "spa", "garden", "balcony", "terrace",
            "concierge", "cinema", "parking", "security", "furnish", "kids", "bbq", "barbe"]


def amenity_icon(name: str) -> str:
    lowered = name.lower()
    return next((icon for kw, icon in AMENITY_ICONS if kw in lowered), DEFAULT_AMENITY_ICON)


def select_top_amenities(amenities: list[str], max_count: int = 8) -> list[str]:
    """Most compelling amenities first, de-duplicated."""
    def rank(a: str) -> int:
        lowered = a.lower()
        return next((i for i, kw in enumerate(PRIORITY) if kw in lowered), len(PRIORITY))

    seen: set[str] = set()
    unique = []
    for a in amenities:
        clean = a.strip()
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            unique.append(clean)
    return sorted(unique, key=rank)[:max_count]


@lru_cache(maxsize=256)
def get_icon(name: str) -> Markup:
    """Inline SVG for e.g. 'mdi:bed'. Uses currentColor, so CSS `color` styles it."""
    prefix, _, icon = name.partition(":")
    path = ICON_DIR / f"{prefix}-{icon}.svg"
    if not path.exists():
        try:
            resp = requests.get(
                f"https://api.iconify.design/{prefix}/{icon}.svg",
                timeout=5,
                headers={"User-Agent": HTTP_USER_AGENT},
            )
            resp.raise_for_status()
            path.write_text(resp.text)
        except requests.RequestException:
            return Markup("")
    return Markup(path.read_text())
