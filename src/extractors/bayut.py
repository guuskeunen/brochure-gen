# src/extractors/bayut.py

import requests
import re
from fastapi import HTTPException
from src.config import BAYUT_BASE_URL, BAYUT_HEADERS
from src.shared_models import PropertyRequest


class BayutExtractor:
    def __init__(self):
        self.base_url = BAYUT_BASE_URL
        self.headers = BAYUT_HEADERS

    def extract(self, url: str) -> PropertyRequest:
        property_id = self._extract_property_id(url)
        if not property_id:
            raise HTTPException(status_code=400, detail="Invalid Bayut URL")

        endpoint = f"/property/{property_id}"
        full_url = self.base_url + endpoint

        try:
            response = requests.get(full_url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            raise HTTPException(
                status_code=500, detail=f"Bayut API request failed: {e}"
            )
        except ValueError:
            raise HTTPException(status_code=500, detail="Invalid JSON from Bayut")

        # Extract data fields
        title = data.get("title", "Untitled")
        price = f"AED {data.get('price', 'N/A')}"

        location_obj = data.get("location", {})
        location_parts = []

        for key in ["country", "city", "community", "sub_community", "cluster"]:
            part = location_obj.get(key)
            if isinstance(part, dict):
                name = part.get("name")
                if name:
                    location_parts.append(name)

        location = " , ".join(location_parts) if location_parts else "Unknown"

        description = data.get("description", "").strip()

        media = data.get("media", {})
        hero_image_url = media.get("cover_photo")
        image_urls = media.get("photos", [])

        amenities_raw = data.get("amenities", [])
        features = []

        for group in amenities_raw:
            if isinstance(group, dict):
                items = group.get("items", [])
                features.extend([item for item in items if isinstance(item, str)])

        return PropertyRequest(
            title=title,
            price=price,
            location=location,
            features=features,
            hero_image_url=hero_image_url,
            brochure_text=description,
            distances=None,
            amenities=None,
            image_urls=image_urls,
            contact=None,
        )

    def _extract_property_id(self, url: str) -> str:
        match = re.search(r"details-(\d+)\.html", url)
        return match.group(1) if match else None
