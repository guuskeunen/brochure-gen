from dotenv import load_dotenv
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from src.render_pages.intro import render_intro_page
from src.render_pages.distance import render_distance_page
from src.render_pages.amenity import render_amenity_page
from src.render_pages.interior import render_interior_page
from src.render_pages.amenities_overview import render_amenities_overview_page
from src.render_pages.contact_info import render_contact_info_page
import traceback
from playwright.sync_api import sync_playwright
from src.extractors.base import get_extractor_for_url
from src.shared_models import PropertyRequest
from src.config import OPENAI_API_KEY, GOOGLE_FONTS_API_KEY
from src.render_pages.utils import render_page_with_layout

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


@app.post("/generate-text")
def generate_text(data: PropertyRequest):
    try:
        brochure_text = generate_brochure_text(data)
        clean_title = generate_clean_title(data)
        clean_location = generate_clean_location(data)

        return {
            "brochure_text": brochure_text,
            "clean_title": clean_title,
            "clean_location": clean_location,
        }
    except Exception as e:
        print("🛑 ERROR in generate_text:", e)
        raise HTTPException(status_code=500, detail=str(e))


def generate_brochure_text(data: PropertyRequest) -> str:
    prompt = f"""
    Write a high-end short brochure title description for this property. Keep it simple to read, do not make use very complex words or long sentences.
    Keep it to 2 sentences max and about 20 words per sentence max. Do not make use of markdown.:

    Example: "Beach Walk Grand 2 by Imtiaz oﬀers a refined coastal lifestyle where
    sophistication meets sea-side stillness. Set on Dubai Islands, it’s more
    than a residence — it’s a statement of taste and a lasting investment in
    the city’s waterfront future"
    Title: {data.title}
    Location: {data.location}
    Key features: {', '.join(data.features)}

    Focus on lifestyle, quality, and exclusivity.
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

    Original location: "{data.location}"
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

    try:
        html = render_full_brochure(data).replace(
            "<!--NEWPAGE-->", '<p style="page-break-after: always;"></p>'
        )
        pdf_bytes = render_pdf_with_playwright(html)
        return Response(content=pdf_bytes, media_type="application/pdf")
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
                    "intro_brochure_text": data.brochure_text or "",
                    "intro_image_url": data.hero_image_url,
                    "intro_location": data.clean_location,
                    "intro_price": data.price,
                    "intro_details": data.details,
                },
                font_name=data.font_name,
                brand_color=data.brand_color,
            )
        )

        # # Add distance page
        # if data.distances and data.distance_image_url:
        #     pages.append(
        #         render_distance_page(
        #             distances=data.distances, distance_image_url=data.distance_image_url
        #         )
        #     )

        # # Add interior pages
        # if data.image_urls:
        #     for interior_image_url in data.image_urls:
        #         pages.append(
        #             render_interior_page(interior_image_url=interior_image_url)
        #         )

        # # Add lobby page
        # if data.lobby_image_url:
        #     pages.append(
        #         render_amenity_page(
        #             amenity_image_url=data.lobby_image_url,
        #             amenity_title="Lobby",
        #         )
        #     )

        # # Add amenity page(s)
        # if data.amenities:
        #     for amenitiy in data.amenities:
        #         if amenitiy.get("url") and amenitiy.get("title"):
        #             pages.append(
        #                 render_amenity_page(
        #                     amenity_image_url=amenitiy["url"],
        #                     amenity_title=amenitiy["title"],
        #                 )
        #             )

        # # Add amenities overview page
        # if data.amenities:
        #     amenities = [amenity["title"] for amenity in data.amenities]
        #     amenities_image_url = data.amenities[0].get(
        #         "url"
        #     )  # use first amenity image as overview

        #     pages.append(
        #         render_amenities_overview_page(
        #             amenities_overview_image_url=amenities_image_url,
        #             amenities_overview_title=amenities,
        #         )
        #     )

        # # Add contact info page
        # if data.contact:
        #     pages.append(render_contact_info_page(contact=data.contact))

        # More pages? Just add here

        # Join sections with clean page-breaks
        content = '<div class="page-break"></div>'.join(pages)
        print("✅ Rendered full brochure with content length:", len(content))

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                @page {{
                    size: 640px auto;
                    margin: 0;
                }}
                html, body {{
                    margin: 0;
                    padding: 0;
                    height: 100%;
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

            content_height = page.evaluate("() => document.body.scrollHeight")
            pdf_bytes = page.pdf(
                width="640px",
                height=f"{content_height}px",
                print_background=True,
                margin={"top": "0in", "bottom": "0in", "left": "0in", "right": "0in"},
                scale=1.0,
            )

            browser.close()
        return pdf_bytes
    finally:
        os.remove(html_path)
