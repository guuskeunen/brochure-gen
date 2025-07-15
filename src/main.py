import os
import json
import requests
from dotenv import load_dotenv
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from weasyprint import HTML
from src.render_pages.intro import render_intro_page
from src.render_pages.distance import render_distance_page
from src.render_pages.amenity import render_amenity_page
from src.render_pages.interior import render_interior_page
from src.render_pages.amenities_overview import render_amenities_overview_page
import traceback

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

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


class PropertyRequest(BaseModel):
    title: str
    price: str
    location: str
    features: List[str]
    hero_image_url: Optional[str] = None
    brochure_text: Optional[str] = None
    distances: Optional[List[dict]] = None
    distance_image_url: Optional[str] = None
    lobby_image_url: Optional[str] = None
    amenities: Optional[List[dict]] = None
    interior_image_urls: Optional[List[str]] = None


FONT_STACK = "'Didot', 'Baskerville', 'Georgia', serif"  # Didot (first) is primary, the rest are fallbacks

headers = {
    "accept": "application/json",
    "X-API-Key": "reelly-682aec0a-lZrRJKuUhhm5XSENG3zeptXTRwhW5ZtJ",
}


@app.post("/extract")
def extract_data(link: LinkRequest):
    res = requests.get(link.url, headers=headers)
    if not res.ok:
        print("Failed to fetch Reelly data:", res.status_code, res.text)
        raise HTTPException(status_code=500, detail="Failed to fetch Reelly data")
    try:
        data = res.json()
    except json.JSONDecodeError:
        print("Invalid JSON from Reelly:", res.text)
        raise HTTPException(status_code=500, detail="Invalid JSON from Reelly")

    title = data.get("name", "Untitled")
    location = data.get("area", "Unknown")
    price = (
        f"{data.get('price_currency', '')} {data.get('min_price', 'N/A')}"
        if data.get("min_price")
        else "Price not available"
    )
    description = (
        data.get("buildings", [])
        and isinstance(data["buildings"][0], list)
        and data["buildings"][0]
        and data["buildings"][0][0].get("Description", "")
    ) or ""
    furnishing = data.get("furnishing", "Not specified")
    amenities = [f.get("name", "") for f in data.get("facilities", [])]

    features = [
        description,
        f"Furnishing: {furnishing}",
        "Facilities: " + ", ".join(amenities),
    ]

    hero_image_url = None
    if data.get("architecture"):
        hero_image_url = data["architecture"][0].get("url")

    map_points = data.get("map_points", [])
    distances = [
        {"name": point["name"], "distance": f"{point['distance_km']} km"}
        for point in map_points
    ]

    # Use first master plan image if available
    master_image_url = None
    if data.get("master_plan"):
        master_image_url = data["master_plan"][0].get("url")

    lobby_url = (
        data.get("lobby", [])
        and isinstance(data["lobby"][0], dict)
        and data["lobby"][0].get("url", "")
    ) or ""

    amenities = []
    for amenity in data.get("facilities", []):
        amenities_title = amenity.get("name", "").strip()
        image_url = amenity.get("image", {}).get("url")
        if amenities_title and image_url:
            amenities.append({"title": amenities_title, "url": image_url})

    interior_image_urls = [img["url"] for img in data.get("interior", [])]

    return {
        "title": title,
        "location": location,
        "price": price,
        "features": features,
        "hero_image_url": hero_image_url,
        "distances": distances,
        "distance_image_url": master_image_url,
        "lobby_image_url": lobby_url,
        "amenities": amenities,
        "interior_image_urls": interior_image_urls,
    }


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


@app.post("/download-pdf")
def download_pdf(data: PropertyRequest):
    if not data:
        print("No data received for PDF generation.")
        raise HTTPException(400, "No data received.")
    try:
        html = render_full_brochure(data).replace(
            "<!--NEWPAGE-->", '<p style="page-break-after: always;"></p>'
        )
        pdf_bytes = HTML(string=html).write_pdf()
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

        # Add distance page
        if data.distances and data.distance_image_url:
            pages.append(
                render_distance_page(
                    distances=data.distances, distance_image_url=data.distance_image_url
                )
            )

        # Add interior pages
        if data.interior_image_urls:
            for interior_image_url in data.interior_image_urls:
                pages.append(
                    render_interior_page(interior_image_url=interior_image_url)
                )

        # Add lobby page
        if data.lobby_image_url:
            pages.append(
                render_amenity_page(
                    amenity_image_url=data.lobby_image_url,
                    amenity_title="Lobby",
                )
            )

        # Add amenity page(s)
        if data.amenities:
            for amenitiy in data.amenities:
                if amenitiy.get("url") and amenitiy.get("title"):
                    pages.append(
                        render_amenity_page(
                            amenity_image_url=amenitiy["url"],
                            amenity_title=amenitiy["title"],
                        )
                    )

        # Add amenities overview page
        if data.amenities:
            amenities = [amenity["title"] for amenity in data.amenities]
            amenities_image_url = data.amenities[0].get(
                "url"
            )  # use first amenity image as overview

            pages.append(
                render_amenities_overview_page(
                    amenities_overview_image_url=amenities_image_url,
                    amenities_overview_title=amenities,
                )
            )

        # More pages? Just add here

        final_html = "<!--NEWPAGE-->".join(pages)
        print("✅ Added HTML pages with final HTML length:", len(final_html))
        return final_html

    except Exception as e:
        print("🛑 ERROR in render_full_brochure:", e)
        print(traceback.format_exc())
        raise
