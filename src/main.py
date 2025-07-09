import requests
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from fastapi import HTTPException
from openai import OpenAI
from pydantic import BaseModel
import os
import json
import re
from dotenv import load_dotenv

# from playwright.async_api import async_playwright
# import asyncio
from fastapi.responses import FileResponse
from weasyprint import HTML
import tempfile
import uuid

load_dotenv()  # This loads your .env file

openai_api_key = os.getenv("OPENAI_API_KEY")

# Check if it's loaded correctly
if not openai_api_key:
    raise ValueError("OPENAI_API_KEY is not set in the environment or .env file")

app = FastAPI()
client = OpenAI(api_key=openai_api_key)

# Allow your React frontend on port 3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # allow_origins=["*"] for all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PropertyRequest(BaseModel):
    title: str
    price: str
    features: list[str]
    location: str


class LinkRequest(BaseModel):
    url: str


headers = {
    "accept": "application/json",
    "X-API-Key": "reelly-682aec0a-lZrRJKuUhhm5XSENG3zeptXTRwhW5ZtJ",
}

# scraper
# @app.post("/extract")
# async def extract_data(link: LinkRequest):
# try:
#     data = await scrape_reelly_data(link.url)
#     return data.model_dump()
# except Exception as e:
#     raise HTTPException(status_code=500, detail=str(e))

# url = link.url
# response = requests.get(url, headers=headers)

# print(response.text)


# reely api
@app.post("/extract")
def extract_data(link: LinkRequest):
    url = link.url
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch data from link: {response.status_code}",
        )

    try:
        data = response.json()
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Invalid JSON from link")

    print("Extracted data:")
    title = data.get("name", "Untitled Project")
    print("Title:", title)
    location = data.get("area", "Unknown")
    print("Location:", location)
    price = (
        data.get("min_price")
        or data.get("units_price_from")
        or data.get("units_price_from")
        or "N/A"
    )
    print("Price:", price)
    currency = data.get("price_currency")

    # Get description from first building
    description = data.get("buildings", [[{}]])[0][0].get(
        "Description", "No description"
    )
    print("Description:", description)

    # Get furnishing info
    furnishing = data.get("furnishing", "Not specified")
    print("Furnishing:", furnishing)

    # Get list of facility names
    facilities = data.get("facilities", [])
    facility_names = [f.get("name", "") for f in facilities]
    # print("Facility names:", facility_names)

    # Build features list
    features = [
        description,
        f"Furnishing: {furnishing}",
        "Facilities: " + ", ".join(facility_names),
    ]
    print("Features:", features)

    return {
        "title": title,
        "price": (
            f"{currency} {price}"
            if isinstance(price, (int, float, str)) and price != "N/A"
            else "Price not available"
        ),
        "features": features,
        "location": location,
    }


async def scrape_reelly_data(url: str) -> PropertyRequest:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print("Navigating to:", url)
        await page.goto(url, wait_until="networkidle")
        print("Page loaded")

        # Title
        try:
            title = await page.locator("h1").first.text_content()
            print("Title:", title)
        except Exception as e:
            print("Error getting title:", e)
            title = None
        if not title:
            title = "Untitled Property"

        # Price
        try:
            price_el = page.locator("div", has_text="From AED").first
            price_text = (
                await price_el.text_content() if await price_el.count() > 0 else "N/A"
            )
            print("Price text:", price_text)
        except Exception as e:
            print("Error getting price:", e)
            price_text = "N/A"
        price = re.search(r"[\d,]+", price_text)
        price = f"From AED {price.group()}" if price else "From AED"

        # Location
        try:
            location_el = page.locator("text=Location").first
            location = (
                await location_el.text_content()
                if await location_el.count() > 0
                else "Unknown"
            )
            print("Location:", location)
        except Exception as e:
            print("Error getting location:", e)
            location = "Unknown"

        # Features
        features = []
        try:
            desc_el = page.locator("text=Description").first
            if await desc_el.count() > 0:
                parent = desc_el.locator("..")
                desc = await parent.text_content()
                print("Description:", desc)
                if desc:
                    features.append(desc)
        except Exception as e:
            print("Error getting description:", e)

        try:
            facilities = await page.locator(
                "div:has-text('Facilities')"
            ).all_text_contents()
            print("Facilities:", facilities)
            features += [f.strip() for f in facilities if f.strip()]
        except Exception as e:
            print("Error getting facilities:", e)

        await browser.close()

        result = PropertyRequest(
            title=title.strip(),
            price=price,
            features=features,
            location=location.strip(),
        )
        print("SCRAPED DATA:", result.model_dump())
        return result
        # return PropertyRequest(
        #     title=title.strip(),
        #     price=price,
        #     features=features,
        #     location=location.strip(),
        # )


@app.post("/generate")
def generate_brochure(data: PropertyRequest):
    try:
        print("Received for brochure:", data)
        content = generate_brochure_text(data.model_dump())
        return {"brochure_text": content}
    except Exception as e:
        print("Error in /generate:", e)
        raise HTTPException(status_code=500, detail=str(e))


def generate_brochure_text(property_data: dict) -> str:
    # Call OpenAI
    prompt = f"""
    Create an engaging, high-end property description for a brochure.
    Property: {property_data['title']}
    Price: {property_data['price']}
    Key Features: {', '.join(property_data['features'])}
    Location: {property_data['location']}

    Write a short paragraph describing the lifestyle and highlight 3 of the most important features.
    """

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a professional real estate marketing copywriter.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )

    return response.choices[0].message.content


@app.post("/download-pdf")
def download_pdf(data: PropertyRequest):
    try:
        # Format brochure text
        brochure = generate_brochure_text(data.model_dump())
        html_content = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    padding: 30px;
                }}
                h1 {{
                    color: #333;
                }}
                .section {{
                    margin-bottom: 20px;
                }}
            </style>
        </head>
        <body>
            <h1>{data.title}</h1>
            <div class="section"><strong>Price:</strong> {data.price}</div>
            <div class="section"><strong>Location:</strong> {data.location}</div>
            <div class="section"><strong>Features:</strong><ul>
                {''.join(f"<li>{f}</li>" for f in data.features)}
            </ul></div>
            <div class="section"><strong>Description:</strong><p>{brochure}</p></div>
        </body>
        </html>
        """

        # Save to a temporary PDF file
        tmp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        HTML(string=html_content).write_pdf(tmp_pdf.name)

        return FileResponse(
            tmp_pdf.name,
            filename=f"{uuid.uuid4()}.pdf",
            media_type="application/pdf",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
