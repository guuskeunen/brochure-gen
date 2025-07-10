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


FONT_STACK = "'Didot', 'Baskerville', 'Georgia', serif"  # Didot (first) is primary, the rest are fallbacks

headers = {
    "accept": "application/json",
    "X-API-Key": "reelly-682aec0a-lZrRJKuUhhm5XSENG3zeptXTRwhW5ZtJ",
}


@app.post("/extract")
def extract_data(link: LinkRequest):
    res = requests.get(link.url, headers=headers)
    if not res.ok:
        raise HTTPException(status_code=500, detail="Failed to fetch Reelly data")
    try:
        data = res.json()
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Invalid JSON from Reelly")

    title = data.get("name", "Untitled")
    location = data.get("area", "Unknown")
    price = (
        f"{data.get('price_currency', '')} {data.get('min_price', 'N/A')}"
        if data.get("min_price")
        else "Price not available"
    )
    description = data.get("buildings", [[{}]])[0][0].get("Description", "")
    furnishing = data.get("furnishing", "Not specified")
    facilities = [f.get("name", "") for f in data.get("facilities", [])]

    features = [
        description,
        f"Furnishing: {furnishing}",
        "Facilities: " + ", ".join(facilities),
    ]

    hero_image_url = None
    if data.get("architecture"):
        hero_image_url = data["architecture"][0].get("url")

    # Extract map_points
    map_points = data.get("map_points", [])
    distances = [
        {"name": point["name"], "distance": f"{point['distance_km']} km"}
        for point in map_points
    ]

    # Use first master plan image if available
    master_image_url = None
    if data.get("master_plan"):
        master_image_url = data["master_plan"][0].get("url")

    return {
        "title": title,
        "location": location,
        "price": price,
        "features": features,
        "hero_image_url": hero_image_url,
        "distances": distances,
        "distance_image_url": master_image_url,
    }


@app.post("/generate-text")
def generate_text(data: PropertyRequest):
    try:
        brochure_text = generate_brochure_text(data)
        return {"brochure_text": brochure_text}
    except Exception as e:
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


# todo delete for testing
# import traceback

# traceback.print_exc()


@app.post("/download-pdf")
def download_pdf(data: PropertyRequest):
    try:
        html = render_full_brochure(data).replace(
            "<!--NEWPAGE-->", '<p style="page-break-after: always;"></p>'
        )
        pdf_bytes = HTML(string=html).write_pdf()
        return Response(content=pdf_bytes, media_type="application/pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def render_full_brochure(data: PropertyRequest) -> str:
    pages = []

    # Add intro
    pages.append(
        render_intro_page(
            title=data.title,
            features=data.features,
            brochure_text=data.brochure_text or "",
            hero_image_url=data.hero_image_url,
        )
    )

    # Add features page
    if data.distances and data.distance_image_url:
        pages.append(render_distance_page(data.distances, data.distance_image_url))

    # More pages? Just add here

    return "<!--NEWPAGE-->".join(pages)


def render_intro_page(title, features, hero_image_url, brochure_text):
    return f"""
    <html>
    <head>
      <style>
        @page {{ size: A4 landscape; margin: 0; }}
        html, body {{ margin: 0; padding: 0; height: 100%; }}
        body {{ font-family: {FONT_STACK}; background: black; }}
        .cover {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
        .hero {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .overlay {{ position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to bottom, rgba(0,0,0,0.5), rgba(0,0,0,0.3)); display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; padding: 2rem; color: #f5f5f5; }}
        h1 {{ font-size: 48pt; font-weight: 300; margin-bottom: 1.5rem; text-shadow: 2px 2px 6px rgba(0,0,0,0.7); }}
        p {{ font-size: 18pt; max-width: 80%; line-height: 1.6; text-shadow: 1px 1px 4px rgba(0,0,0,0.6); }}
      </style>
    </head>
    <body>
      <div class="cover">
        {'<img class="hero" src="' + hero_image_url + '" />' if hero_image_url else ''}
        <div class="overlay">
          <h1>{title}</h1>
          <p>{brochure_text}</p>
        </div>
      </div>
    </body>
    </html>
    """


def render_distance_page(distances: List[dict], background_image_url: str = "") -> str:
    distance_items = "".join(
        f"<div class='row'><span class='label'>{item['name']}</span><span class='value'>{item['distance']}</span></div>"
        for item in distances
    )

    return f"""
    <html>
    <head>
      <style>
        @page {{ size: A4 landscape; margin: 0; }}
        html, body {{
          margin: 0;
          padding: 0;
          height: 100%;
          font-family: {FONT_STACK};
        }}
        .container {{
          display: flex;
          width: 100%;
          height: 100%;
        }}
        .image {{
          flex: 3;
          background: url('{background_image_url}') center/cover no-repeat;
        }}
        .info {{
          flex: 1;
          background: white;
          padding: 2rem;
          display: flex;
          flex-direction: column;
          overflow-y: auto;
        }}
        h2 {{
          font-size: 36pt;
          margin-bottom: 1.5rem;
          color: #111;
        }}
        .row {{
          display: flex;
          justify-content: space-between;
          align-items: center;      /* vertically center items */
          font-size: 18pt;
          padding: 0.5rem 0;
          border-bottom: 1px solid #ccc;
        }}
        .row:last-child {{ 
          flex-shrink: 0;
          white-space: nowrap;
          margin-left: 1rem;       /* a little gap from the name */
          border-bottom: none; }}
        .label, .value {{
          width: 48%;
          word-wrap: break-word;
        }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="image"></div>
        <div class="info">
          <h2>Distances</h2>
          {distance_items}
        </div>
      </div>
    </body>
    </html>
    """
