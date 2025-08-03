import io
import os
import requests
from PIL import Image
from typing import Union
import base64
from src.config import MAX_PAGE_WIDTH

# Default JPEG quality settings, 100% is best quality, 0% is worst
DEFAULT_JPEG_QUALITY = 55
GALLERY_QUALITY = 50
HERO_QUALITY = 75
FLOOR_PLAN_QUALITY = 60
HEADSHOT_QUALITY = 60
AGENCY_LOGO_QUALITY = 55
MAP_QUALITY = 45

COMPRESSED_DIR = "/tmp/compressed_images"
os.makedirs(COMPRESSED_DIR, exist_ok=True)


def download_image(url: str) -> Image.Image:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content))


def compress_image(
    image: Image.Image,
    quality: int = DEFAULT_JPEG_QUALITY,
    max_width: int = MAX_PAGE_WIDTH,
) -> bytes:
    if image.mode in ("RGBA", "P"):
        image = image.convert("RGB")

    width_percent = min(max_width / image.width, 1.0)
    if width_percent < 1.0:
        new_height = int(image.height * width_percent)
        image = image.resize((max_width, new_height), Image.LANCZOS)

    output = io.BytesIO()
    image.save(output, format="JPEG", quality=quality, optimize=True)
    return output.getvalue()


def compress_image_from_url(url: str, quality: int = DEFAULT_JPEG_QUALITY) -> str:
    try:
        img = download_image(url)
        compressed_bytes = compress_image(img, quality)
        filename = os.path.basename(url.split("?")[0])
        output_path = os.path.join(COMPRESSED_DIR, filename.replace(".", "_") + ".jpg")
        with open(output_path, "wb") as f:
            f.write(compressed_bytes)
        return output_path
    except Exception as e:
        print(f"Failed to compress image {url}: {e}")
        return url


def is_base64_image(data: str) -> bool:
    return isinstance(data, str) and data.startswith("data:image")


def compress_uploaded_or_base64(data: Union[str, bytes], quality: int = 60) -> str:
    try:
        if isinstance(data, str):
            if is_base64_image(data):
                header, base64_data = data.split(",", 1)
                decoded = base64.b64decode(base64_data)
            elif os.path.exists(data):
                with open(data, "rb") as f:
                    decoded = f.read()
            else:
                print(f"⚠️ Unrecognized image format: {data[:30]}...")
                return data
        elif isinstance(data, bytes):
            decoded = data
        else:
            return data

        image = Image.open(io.BytesIO(decoded))
        compressed = compress_image(image, quality)

        output_filename = f"upload_{hash(data)}.jpg"
        output_path = os.path.join(COMPRESSED_DIR, output_filename)
        with open(output_path, "wb") as f:
            f.write(compressed)

        return output_path
    except Exception as e:
        print(f"⚠️ Error compressing image: {e}")
        return data


def compress_property_images(data) -> None:
    if data.image_urls:
        data.image_paths = [
            compress_image_from_url(url, quality=GALLERY_QUALITY)
            for url in data.image_urls
        ]

    if data.hero_image_url:
        data.hero_image_path = compress_image_from_url(
            data.hero_image_url, quality=HERO_QUALITY
        )

    if data.floor_plan_url:
        data.floor_plan_path = compress_image_from_url(
            data.floor_plan_url, quality=FLOOR_PLAN_QUALITY
        )

    if data.contact:
        if data.contact.headshot:
            data.contact.headshot = compress_uploaded_or_base64(
                data.contact.headshot, quality=HEADSHOT_QUALITY
            )

        if data.contact.agency_logo:
            data.contact.agency_logo = compress_uploaded_or_base64(
                data.contact.agency_logo, quality=AGENCY_LOGO_QUALITY
            )

    if data.location and data.location.map_image_base64:
        data.location.map_image_base64 = compress_uploaded_or_base64(
            data.location.map_image_base64, quality=MAP_QUALITY
        )


def encode_image_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")
