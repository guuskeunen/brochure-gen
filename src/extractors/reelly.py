import requests
import json
from fastapi import HTTPException
from src.shared_models import PropertyRequest, PropertyDetails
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

        # Extract basic unit info from first available unit block
        unit_blocks = data.get("unit_blocks", [])
        bedrooms = None
        bathrooms = None
        area = None

        # Use the first valid unit block (you can enhance this later)
        for block in unit_blocks:
            name = block.get("name", "").lower()
            if "studio" in name:
                bedrooms = 0
            elif "1 bedroom" in name:
                bedrooms = 1
            elif "2 bedroom" in name:
                bedrooms = 2
            elif "1.5 bedroom" in name or "1,5 bedroom" in name:
                bedrooms = 1.5
            elif "2.5 bedroom" in name or "2,5 bedroom" in name:
                bedrooms = 2.5

            area = block.get("units_area_from_m2")
            if bedrooms is not None:
                break  # Use the first matched unit block

        # Build Details model
        details = PropertyDetails(
            bedrooms=bedrooms,
            bathrooms=None,  # Not available in Reelly data directly
            area=str(area) if area else None,
            completion_date=data.get("completion_datetime"),
        )

        return PropertyRequest(
            title=title,
            price=price,
            location=location,
            features=features,
            hero_image_url=hero_image_url,
            brochure_text=description,
            distances=distances,
            amenities=amenities,
            image_urls=interior_image_urls,
            contact=None,  # Optional, left as None unless extracted elsewhere
            details=details,
        )
