import os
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
import tempfile
from playwright.sync_api import sync_playwright
from src.extractors.base import get_extractor_for_url
from src.shared_models import PropertyRequest, ContactInfo
from src.config import OPENAI_API_KEY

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


class ContactInfo(BaseModel):
    headshot: Optional[str] = None
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    agency_name: Optional[str] = None
    agency_logo: Optional[str] = None
    agency_website: Optional[str] = None


class PropertyRequest(BaseModel):
    title: str
    price: str
    location: str
    features: Optional[List[str]] = None
    hero_image_url: Optional[str] = None
    brochure_text: Optional[str] = None
    distances: Optional[List[dict]] = None
    amenities: Optional[List[dict]] = None
    interior_image_urls: Optional[List[str]] = None
    contact: Optional[ContactInfo] = None


@app.post("/extract")
def extract_data(link: LinkRequest):
    extractor = get_extractor_for_url(link.url)
    return extractor.extract(link.url)


@app.post("/generate-text")
def generate_text(data: PropertyRequest):
    try:
        brochure_text = generate_brochure_text(data)
        return {"brochure_text": brochure_text}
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


@app.post("/generate-pdf")
def generate_pdf(data: PropertyRequest):
    if not data:
        print("No data received for PDF generation.")
        raise HTTPException(400, "No data received.")
    try:
        html = render_full_brochure(data).replace(
            "<!--NEWPAGE-->", '<p style="page-break-after: always;"></p>'
        )
        pdf_bytes = render_pdf_with_playwright(html)
        return Response(content=pdf_bytes, media_type="application/pdf")
    except Exception as e:
        print("🛑 ERROR in download_pdf:", e)
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)


def render_full_brochure(data: PropertyRequest) -> str:
    pages = []

    try:
        # Add intro
        pages.append(
            render_intro_page(
                intro_title=data.title,
                intro_features=data.features,
                intro_brochure_text=data.brochure_text or "",
                intro_image_url=data.hero_image_url,
            )
        )

        # # Add distance page
        # if data.distances and data.distance_image_url:
        #     pages.append(
        #         render_distance_page(
        #             distances=data.distances, distance_image_url=data.distance_image_url
        #         )
        #     )

        # Add interior pages
        if data.interior_image_urls:
            for interior_image_url in data.interior_image_urls:
                pages.append(
                    render_interior_page(interior_image_url=interior_image_url)
                )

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

        # Add contact info page
        if data.contact:
            pages.append(render_contact_info_page(contact=data.contact))

        # More pages? Just add here

        # final_html = "<!--NEWPAGE-->".join(pages)
        # print("✅ Added HTML pages with final HTML length:", len(final_html))
        # return final_html

        # Join sections with clean page-breaks
        content = '<div class="page-break"></div>'.join(pages)
        print("✅ Rendered full brochure with content length:", len(content))

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                @page {{
                    size: A4 landscape;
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
    # Write the HTML content to a temporary file
    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".html", mode="w", encoding="utf-8"
    ) as f:
        html_path = f.name
        f.write(html_content)

    # Use Playwright to open the file and generate a PDF
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Open the local HTML file
        page.goto("file://" + os.path.abspath(html_path))

        # Wait for page to fully load
        page.wait_for_load_state("networkidle")

        # Create PDF with A4 layout
        pdf_bytes = page.pdf(
            format="A4",
            print_background=True,
            margin={
                "top": "0.4in",
                "bottom": "0.4in",
                "left": "0.4in",
                "right": "0.4in",
            },
            scale=1.0,
        )

        browser.close()

    os.remove(html_path)
    return pdf_bytes
