from dotenv import load_dotenv
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
import traceback
from src.extractors.base import get_extractor_for_url
from src.shared_models import PropertyRequest
from src.config import OPENAI_API_KEY, GOOGLE_FONTS_API_KEY, GOOGLE_MAPS_EMBED_API_KEY
from src.render_pages.utils import render_page_with_layout
from src.image_sorter import sort_image_paths_by_quality
from src.select_amenities import select_top_amenities
from src.utils import is_dark
from src.map_utils import get_static_map_image, get_google_maps_link
from src.image_utils import compress_property_images, encode_image_base64

app = FastAPI()
client = OpenAI(api_key=OPENAI_API_KEY)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LinkRequest(BaseModel):
    url: str


@app.get("/api/google-fonts-key")
def get_google_fonts_key():
    return {"key": GOOGLE_FONTS_API_KEY}


@app.post("/extract")
def extract_data(link: LinkRequest):
    extractor = get_extractor_for_url(link.url)
    return extractor.extract(link.url)


@app.post("/generate-description")
def generate_description(data: PropertyRequest):
    try:
        description = generate_property_description(data)
        clean_title = generate_clean_title(data)
        clean_location = generate_clean_location(data)

        return {
            "description": description,
            "clean_title": clean_title,
            "clean_location": clean_location,
        }
    except Exception as e:
        print("🛑 ERROR in generate_description:", e)
        raise HTTPException(status_code=500, detail=str(e))


def generate_property_description(data: PropertyRequest) -> str:
    prompt = f"""
    You're a professional copywriter for luxury real estate brochures.

    Write a **refined and aspirational** brochure description for a high-end property using **clear and concise language**. Keep it tasteful, with no marketing buzzwords or exaggerated claims.

    Format:
    - Write **2 sentences maximum**
    - Each sentence should be **18 words or fewer**
    - No curly quotes, no markdown

    Focus on:
    - Location appeal
    - Furnishing or smart features
    - Lifestyle experience
    - Investment potential (optional)

    Tone: Elegant, exclusive, and professional

    Property Details:
    - Title: {data.title}
    - Location: {data.location}
    - Features: {', '.join(data.features)}

    Now write a clean, concise brochure description for this property that fits beautifully into a high-end design layout.
    """

    res = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a luxury real estate marketing expert.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )
    return res.choices[0].message.content.strip()


def generate_clean_title(data: PropertyRequest) -> str:
    prompt = f"""
    Rewrite the following property title into a short, attractive real estate listing title. 
    Remove marketing fluff like "High ROI", "Ready Soon", or "Investment".
    Remove any unnecessary details or mention of the location.
    Keep it under 10 words and avoid using all caps.

    Original title: "{data.title}"
    Location: "{data.location}"
    Features: {', '.join(data.features or [])}
    """

    res = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a real estate copywriting expert."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.6,
    )
    return res.choices[0].message.content.strip()


def generate_clean_location(data: PropertyRequest) -> str:
    prompt = f"""
    Simplify the following real estate property location for use in a brochure headline or title. 
    Keep only the most recognizable elements (like building name, area, and city). Remove redundant or overly detailed parts.

    Original location: "{data.location.name}"
    """

    res = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a real estate location formatting assistant.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
    )
    return res.choices[0].message.content.strip()


@app.post("/generate-pdf")
def generate_pdf(data: PropertyRequest):
    if not data:
        print("No data received for PDF generation.")
        raise HTTPException(400, "No data received.")

    # Normalize agency website cleanly
    if (
        hasattr(data.contact, "agency_website")
        and data.contact.agency_website
        and not data.contact.agency_website.startswith("http")
    ):
        data.contact.agency_website = "https://" + data.contact.agency_website

    # Compress and encode images
    compress_property_images(data)

    # Now sort compressed image paths, to ensure the best images are used
    if data.image_paths:
        data.sorted_image_paths = sort_image_paths_by_quality(data.image_paths)

    # Sort amenities based on priority, to ensure the most important ones are highlighted
    data.sorted_amenities = select_top_amenities(data.features or [])

    # Set dark text based on brand color
    if data.brand_color:
        data.dark_text = is_dark(data.brand_color)

    # Prepare Google Maps link and static map image
    image_bytes = get_static_map_image(
        data.location.coordinates.lat,
        data.location.coordinates.lng,
        GOOGLE_MAPS_EMBED_API_KEY,
    )
    data.location.map_image_base64 = "data:image/png;base64," + encode_image_base64(
        image_bytes
    )
    data.location.google_maps_link = get_google_maps_link(
        data.location.coordinates.lat, data.location.coordinates.lng
    )

    try:
        html = render_full_brochure(data).replace(
            "<!--NEWPAGE-->", '<p style="page-break-after: always;"></p>'
        )
        pdf_bytes = render_pdf_with_playwright(html)

        # 🔽 Write temp file
        import tempfile

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(pdf_bytes)
            input_pdf_path = tmp.name

        # 🔧 Compress
        output_pdf_path = input_pdf_path.replace(".pdf", "_compressed.pdf")
        compress_pdf_with_ghostscript(input_pdf_path, output_pdf_path)

        with open(output_pdf_path, "rb") as f:
            compressed_bytes = f.read()

        return Response(content=compressed_bytes, media_type="application/pdf")

    except Exception as e:
        print("🛑 ERROR in generate_pdf:", e)
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)


def render_full_brochure(data: PropertyRequest) -> str:
    pages = []

    try:
        # Add intro
        pages.append(
            render_page_with_layout(
                "intro_page.html.j2",
                {
                    "intro_contact": data.contact,
                    "intro_title": data.clean_title,
                    "intro_features": data.features,
                    "intro_brochure_text": data.description or "",
                    "intro_hero_image_path": data.hero_image_path,
                    "intro_location": data.clean_location,
                    "intro_price": data.price,
                    "intro_details": data.details,
                },
                brand_color=data.brand_color,
            )
        )

        # Add highlights page
        pages.append(
            render_page_with_layout(
                "highlights_page.html.j2",
                {
                    "contact": data.contact,
                    "floor_plan_path": data.floor_plan_path,
                    "sorted_image_paths": data.sorted_image_paths[:4],
                    "sorted_amenities": data.sorted_amenities or [],
                    "description": data.description or "",
                    "location": data.location,
                    "dark_text": data.dark_text,
                },
                brand_color=data.brand_color,
            )
        )

        # More pages? Just add here

        # Join sections with clean page-breaks
        content = '<div class="page-break"></div>'.join(pages)
        print("✅ Rendered full brochure with content length:", len(content))

        # Store the HTML content in debug.html for debugging
        with open("debug.html", "w", encoding="utf-8") as debug_file:
            debug_file.write(content)

        font_url = f"https://fonts.googleapis.com/css2?family={data.font_name.replace(' ', '+')}&display=swap"

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <link href="{font_url}" rel="stylesheet" />
            <style>
                @page {{
                    size: 640px auto;
                    margin: 0;
                }}
                html, body {{
                    margin: 0;
                    padding: 0;
                    height: 100%;
                    font-family: '{data.font_name}', sans-serif;
                }}
                .page-break {{
                    page-break-after: always;
                }}
            </style>
        </head>
        <body>
            {content}
        </body>
        </html>
        """
    except Exception as e:
        print("🛑 ERROR in render_full_brochure:", e)
        print(traceback.format_exc())
        raise


def render_pdf_with_playwright(html_content: str) -> bytes:
    import tempfile, os
    from playwright.sync_api import sync_playwright

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".html", mode="w", encoding="utf-8"
    ) as f:
        html_path = f.name
        f.write(html_content)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--disable-software-rasterizer",
                ],
            )
            context = browser.new_context()
            page = context.new_page()

            # ✅ SAFER: load HTML via file:// URL to avoid memory crashes
            page.goto(f"file://{html_path}", wait_until="load")

            pdf_bytes = page.pdf(
                width="640px",
                height="960px",
                print_background=True,
                margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"},
                scale=1.0,
            )

            browser.close()
        return pdf_bytes
    finally:
        os.remove(html_path)


def compress_pdf_with_ghostscript(input_pdf_path: str, output_pdf_path: str):
    import subprocess

    gs_command = [
        "gs",
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        "-dPDFSETTINGS=/prepress",  # preserves images
        "-dDownsampleColorImages=true",  # enable manual compression
        "-dColorImageResolution=120",  # adjust dpi for color images
        "-dGrayImageResolution=120",  # adjust dpi for grayscale images
        "-dMonoImageResolution=150",  # adjust dpi for mono images
        "-dAutoFilterColorImages=true",
        "-dAutoFilterGrayImages=true",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={output_pdf_path}",
        input_pdf_path,
    ]

    subprocess.run(gs_command, check=True)
