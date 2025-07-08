import requests
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from openai import OpenAI
from pydantic import BaseModel
import os
import json
from dotenv import load_dotenv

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
    allow_origins=["http://localhost:3000"], # allow_origins=["*"] for all origins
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
    "X-API-Key": "reelly-682aec0a-lZrRJKuUhhm5XSENG3zeptXTRwhW5ZtJ"
}

@app.post("/extract")
def extract_data(link: LinkRequest):
    url = link.url
    response = requests.get(url, headers=headers)

    print(response.text)
    data = json.loads(response.text)

    # Now extract from `data`, NOT response.text
    title = data.get("name", "Untitled Project")
    buildings = data.get("buildings", [[{}]])
    description = buildings[0][0].get("Description", "No description")
    furnishing = data.get("furnishing", "Not specified")
    facilities = data.get("facilities", [])
    facility_names = [f.get("name", "") for f in facilities]
    location = data.get("area", "Unknown")

    # TODO: Scrape or parse the property page (for now: return dummy)
    return {
    "title": response.text(),
    "price": "N/A",
    "features": [
        response.text["buildings"][0][0]["Description"],
        "Furnishing: " + response.text["furnishing"],
        "Facilities: " + ", ".join([f["name"] for f in response.text["facilities"]])
    ],
    "location": response.text["area"]
    }
#url = "https://search-listings-production.up.railway.app/v1/property-markers"
#2337
#url = "https://search-listings-production.up.railway.app/v1/properties/2337"

@app.post("/generate")
def generate_brochure(data: PropertyRequest):
    content = generate_brochure_text(data.model_dump())
    return {"brochure_text": content}

def generate_brochure_text(property_data: dict) -> str:
    # # Hardcoded example data
    # property_data = {
    #     "title": "Luxury Villa in Palm Jumeirah",
    #     "price": "AED 25,000,000",
    #     "features": [
    #         "Private beach access",
    #         "Infinity pool",
    #         "Smart home system",
    #         "5 bedrooms",
    #         "Panoramic sea view"
    #     ],
    #     "location": "Palm Jumeirah, Dubai"
    # }

    # Call OpenAI
    prompt = f"""
    Create an engaging, high-end property description for a brochure.
    Property: {property_data['title']}
    Price: {property_data['price']}
    Key Features: {', '.join(property_data['features'])}
    Location: {property_data['location']}

    Write 3 bullet points highlighting top features, and a short paragraph describing the lifestyle.
    """

    response = client.chat.completions.create(model="gpt-4o",
    messages=[
        {"role": "system", "content": "You are a professional real estate marketing copywriter."},
        {"role": "user", "content": prompt}
    ],
    temperature=0.7)

    return response.choices[0].message.content
