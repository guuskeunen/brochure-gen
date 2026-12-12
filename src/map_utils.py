"""Static location map for the brochure.

Uses Google Static Maps when GOOGLE_MAPS_API_KEY is set, otherwise stitches
OpenStreetMap tiles (no key needed), restyles them into a soft monochrome
tinted with the brand colour and draws a marker. Tiles are cached on disk;
keep volume low per the OSM tile usage policy.
"""

import io
import math
from typing import Optional

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from src.config import CACHE_DIR, GOOGLE_MAPS_API_KEY, HTTP_USER_AGENT
from src.image_utils import compress_image, to_data_uri

TILE_SIZE = 256
TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_ATTRIBUTION = "© OpenStreetMap contributors"
GOOGLE_ATTRIBUTION = "Map data © Google"

_TILE_DIR = CACHE_DIR / "tiles"
_TILE_DIR.mkdir(parents=True, exist_ok=True)


def get_google_maps_link(lat: float, lng: float) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"


def get_map_image(lat: float, lng: float, brand_color: str, width=560, height=360, zoom=14) -> Optional[tuple[str, str]]:
    """Return (data_uri, attribution) or None when no map could be made."""
    try:
        if GOOGLE_MAPS_API_KEY:
            return _google_map(lat, lng, brand_color, width, height, zoom), GOOGLE_ATTRIBUTION
        return _tile_map(lat, lng, brand_color, width, height, zoom), OSM_ATTRIBUTION
    except Exception as e:
        print(f"⚠️  Map unavailable: {e}")
        return None


def _google_map(lat, lng, brand_color, width, height, zoom) -> str:
    color = "0x" + brand_color.lstrip("#")
    resp = requests.get(
        "https://maps.googleapis.com/maps/api/staticmap",
        params={
            "center": f"{lat},{lng}",
            "zoom": zoom,
            "size": f"{width}x{height}",
            "scale": 2,
            "markers": f"color:{color}|{lat},{lng}",
            "style": "feature:poi|visibility:simplified",
            "key": GOOGLE_MAPS_API_KEY,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return to_data_uri(resp.content, resp.headers.get("content-type", "image/png"))


def _tile(z: int, x: int, y: int) -> Image.Image:
    path = _TILE_DIR / f"{z}_{x}_{y}.png"
    if not path.exists():
        resp = requests.get(TILE_URL.format(z=z, x=x, y=y), timeout=15, headers={"User-Agent": HTTP_USER_AGENT})
        resp.raise_for_status()
        path.write_bytes(resp.content)
    return Image.open(path).convert("RGB")


def _tile_map(lat, lng, brand_color, width, height, zoom) -> str:
    # Fetch one zoom level deeper at 2x the size: same area, twice the pixels.
    scale = 2
    z = zoom + 1
    w, h = width * scale, height * scale

    # Position of the point in global pixel coordinates (Web Mercator).
    n = 2**z
    px = (lng + 180) / 360 * n * TILE_SIZE
    py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * TILE_SIZE

    left, top = px - w / 2, py - h / 2
    canvas = Image.new("RGB", (w, h), "#f2f2f2")
    for tx in range(int(left // TILE_SIZE), int((left + w) // TILE_SIZE) + 1):
        for ty in range(int(top // TILE_SIZE), int((top + h) // TILE_SIZE) + 1):
            if 0 <= ty < n:
                canvas.paste(_tile(z, tx % n, ty), (int(tx * TILE_SIZE - left), int(ty * TILE_SIZE - top)))

    canvas = _stylize(canvas, brand_color)
    _draw_pin(canvas, w / 2, h / 2, brand_color, scale)
    data, mime = compress_image(canvas, quality=85, max_width=w)
    return to_data_uri(data, mime)


def _stylize(img: Image.Image, brand_color: str) -> Image.Image:
    """Busy OSM colours -> calm, light monochrome with a hint of the brand."""
    gray = ImageOps.autocontrast(ImageOps.grayscale(img), cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(0.75)
    dark = tuple(int(c * 0.55 + 70 * 0.45) for c in _rgba(brand_color, 255)[:3])
    return ImageOps.colorize(gray, black=dark, white="#fbfbfa", mid="#d9dbde")


def _draw_pin(img: Image.Image, cx: float, cy: float, color: str, scale: int) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    r = 13 * scale
    # soft halo, then a solid dot with a white ring
    draw.ellipse([cx - r * 2.4, cy - r * 2.4, cx + r * 2.4, cy + r * 2.4], fill=_rgba(color, 45))
    draw.ellipse([cx - r - 4 * scale, cy - r - 4 * scale, cx + r + 4 * scale, cy + r + 4 * scale], fill=(255, 255, 255, 255))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_rgba(color, 255))


def _rgba(hex_color: str, alpha: int) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha
    except ValueError:
        return 31, 58, 95, alpha
