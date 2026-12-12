"""Download, cache, compress and embed images.

Every image ends up as a JPEG data URI inside the brochure HTML, so the same
HTML works for the browser preview and for the PDF renderer. Downloads and
compressed variants are cached on disk, so re-rendering the preview after a
colour change is fast.
"""

import base64
import hashlib
import io
from typing import Optional

import requests
from PIL import Image, ImageOps

from src.config import CACHE_DIR, HTTP_USER_AGENT, MAX_IMAGE_WIDTH

# JPEG quality per use; 100 is best.
HERO_QUALITY = 78
GALLERY_QUALITY = 70
FLOOR_PLAN_QUALITY = 75
HEADSHOT_QUALITY = 80
LOGO_QUALITY = 85

_RAW_DIR = CACHE_DIR / "raw"
_OUT_DIR = CACHE_DIR / "compressed"
_RAW_DIR.mkdir(parents=True, exist_ok=True)
_OUT_DIR.mkdir(parents=True, exist_ok=True)


def _key(*parts: object) -> str:
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()


def load_image_bytes(src: str) -> Optional[bytes]:
    """Raw bytes for an http(s) URL (disk cached) or a data URI."""
    if not src:
        return None
    if src.startswith("data:image"):
        try:
            return base64.b64decode(src.split(",", 1)[1])
        except (IndexError, ValueError):
            return None
    if not src.startswith(("http://", "https://")):
        return None

    cached = _RAW_DIR / _key(src)
    if cached.exists():
        return cached.read_bytes()
    try:
        resp = requests.get(src, timeout=20, headers={"User-Agent": HTTP_USER_AGENT})
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"⚠️  Image download failed: {src[:80]} ({e})")
        return None
    cached.write_bytes(resp.content)
    return resp.content


def open_image(data: bytes) -> Optional[Image.Image]:
    try:
        img = Image.open(io.BytesIO(data))
        return ImageOps.exif_transpose(img)
    except Exception as e:  # PIL raises many types for bad input
        print(f"⚠️  Not a readable image: {e}")
        return None


def compress_image(image: Image.Image, quality: int, max_width: int = MAX_IMAGE_WIDTH, keep_alpha=False) -> tuple[bytes, str]:
    if image.width > max_width:
        image = image.resize((max_width, int(image.height * max_width / image.width)), Image.LANCZOS)

    output = io.BytesIO()
    if keep_alpha and image.mode in ("RGBA", "LA", "P"):
        image.convert("RGBA").save(output, format="PNG", optimize=True)
        return output.getvalue(), "image/png"
    image.convert("RGB").save(output, format="JPEG", quality=quality, optimize=True, progressive=True)
    return output.getvalue(), "image/jpeg"


def to_data_uri(data: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def prepare_image(src: Optional[str], quality: int = GALLERY_QUALITY, max_width: int = MAX_IMAGE_WIDTH, keep_alpha=False) -> Optional[str]:
    """Return a compressed data URI for `src`, or None if it can't be loaded."""
    if not src:
        return None
    cache_file = _OUT_DIR / _key(src, quality, max_width, keep_alpha)
    if cache_file.exists():
        return cache_file.read_text()

    raw = load_image_bytes(src)
    image = open_image(raw) if raw else None
    if image is None:
        return None
    data, mime = compress_image(image, quality, max_width, keep_alpha)
    uri = to_data_uri(data, mime)
    cache_file.write_text(uri)
    return uri
