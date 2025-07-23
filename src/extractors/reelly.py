import requests
import json
from fastapi import HTTPException
from src.shared_models import PropertyRequest
from src.config import REELLY_HEADERS


class ReellyExtractor:
    def __init__(self):
        self.headers = REELLY_HEADERS

    def extract(self, url: str) -> PropertyRequest:
        res = requests.get(url, headers=self.headers)
        if not res.ok:
            print("Failed to fetch Reelly data:", res.status_code, res.text)
            raise HTTPException(status_code=500, detail="Failed to fetch Reelly data")

        try:
            data = res.json()
        except json.JSONDecodeError:
            print("Invalid JSON from Reelly:", res.text)
            raise HTTPException(status_code=500, detail="Invalid JSON from Reelly")

        title = data.get("name") or "Untitled"
        location = data.get("area") or "Unknown"

        price = (
            f"{data.get('price_currency', '')} {data.get('min_price', 'N/A')}"
            if data.get("min_price") is not None
            else "Price not available"
        )

        # Description extraction from nested building structure
        description = ""
        buildings = data.get("buildings", [])
        if (
            isinstance(buildings, list)
            and len(buildings) > 0
            and isinstance(buildings[0], list)
            and len(buildings[0]) > 0
            and isinstance(buildings[0][0], dict)
        ):
            description = buildings[0][0].get("Description", "")

        furnishing = data.get("furnishing", "Not specified")

        amenities_raw = data.get("facilities", [])
        amenities_names = [
            f.get("name", "") for f in amenities_raw if isinstance(f, dict)
        ]

        features = [
            description,
            f"Furnishing: {furnishing}",
            "Facilities: " + ", ".join(amenities_names),
        ]

        hero_image_url = ""
        architecture = data.get("architecture", [])
        if isinstance(architecture, list) and len(architecture) > 0:
            hero_image_url = architecture[0].get("url", "")

        map_points = data.get("map_points", [])
        distances = [
            {"name": p["name"], "distance": f"{p['distance_km']} km"}
            for p in map_points
            if isinstance(p, dict) and "name" in p and "distance_km" in p
        ]

        amenities = []
        for a in amenities_raw:
            if not isinstance(a, dict):
                continue
            name = a.get("name", "").strip()
            img_url = a.get("image", {}).get("url", "")
            if name and img_url:
                amenities.append({"title": name, "url": img_url})

        interior_image_urls = [
            img.get("url", "")
            for img in data.get("interior", [])
            if isinstance(img, dict) and "url" in img
        ]

        return PropertyRequest(
            title=title,
            price=price,
            location=location,
            features=features,
            hero_image_url=hero_image_url,
            brochure_text=description,
            distances=distances,
            amenities=amenities,
            interior_image_urls=interior_image_urls,
            contact=None,  # Optional, left as None unless extracted elsewhere
        )
