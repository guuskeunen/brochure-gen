import requests
from fastapi import FastAPI
import openai
import os
from pydantic import BaseModel

#url = "https://search-listings-production.up.railway.app/v1/property-markers"
#2337
url = "https://search-listings-production.up.railway.app/v1/properties/2337"

headers = {
    "accept": "application/json",
    "X-API-Key": "reelly-682aec0a-lZrRJKuUhhm5XSENG3zeptXTRwhW5ZtJ"
}

response = requests.get(url, headers=headers)

print(response.text)

#openai.api_key = "sk-..."  # Use environment variable in production

app = FastAPI()

class PropertyRequest(BaseModel):
    title: str
    price: str
    features: list[str]
    location: str

@app.post("/generate")
def generate_brochure(data: PropertyRequest):
    content = generate_brochure_text(data.model_dump())
    return {"brochure_text": content}

#openai.api_key = os.getenv("OPENAI_API_KEY")

app = FastAPI()

@app.get("/generate")
def generate_brochure_text():
    # Hardcoded example data
    property_data = {
        "title": "Luxury Villa in Palm Jumeirah",
        "price": "AED 25,000,000",
        "features": [
            "Private beach access",
            "Infinity pool",
            "Smart home system",
            "5 bedrooms",
            "Panoramic sea view"
        ],
        "location": "Palm Jumeirah, Dubai"
    }

    # Call OpenAI
    prompt = f"""
    Create an engaging, high-end property description for a brochure.
    Property: {property_data['title']}
    Price: {property_data['price']}
    Key Features: {', '.join(property_data['features'])}
    Location: {property_data['location']}

    Write 3 bullet points highlighting top features, and a short paragraph describing the lifestyle.
    """

    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a professional real estate marketing copywriter."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    return {"brochure_text": response['choices'][0]['message']['content']}
