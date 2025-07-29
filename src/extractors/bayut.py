# src/extractors/bayut.py

import requests
import re
from fastapi import HTTPException
from src.config import BAYUT_BASE_URL, BAYUT_HEADERS
from src.shared_models import PropertyRequest, PropertyDetails, Coordinates, Location
from datetime import datetime


class BayutExtractor:
    def __init__(self):
        self.base_url = BAYUT_BASE_URL
        self.headers = BAYUT_HEADERS

    def extract(self, url: str) -> PropertyRequest:
        property_id = self._extract_property_id(url)
        if not property_id:
            print("🛑 ERROR: Invalid Bayut URL:", url)
            raise HTTPException(status_code=400, detail="Invalid Bayut URL")

        endpoint = f"/property/{property_id}"
        full_url = self.base_url + endpoint

        try:
            response = requests.get(full_url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            print("🛑 ERROR in Bayut API request:", e)
            raise HTTPException(
                status_code=500, detail=f"Bayut API request failed: {e}"
            )
        except ValueError:
            print("🛑 ERROR in Bayut API response parsing:", response.text)
            raise HTTPException(status_code=500, detail="Invalid JSON from Bayut")

        # Extract data fields
        title = data.get("title", "Untitled")

        raw_value = data.get("price", "N/A")
        try:
            price_number = float(raw_value)
            price = f"AED {int(price_number):,}"
        except (ValueError, TypeError):
            price = "N/A"

        location_obj = data.get("location", {})
        coordinates_obj = location_obj.get("coordinates", {})

        coordinates = Coordinates(
            lat=coordinates_obj.get("lat"), lng=coordinates_obj.get("lng")
        )

        location_parts = []
        for key in ["country", "city", "community", "sub_community", "cluster"]:
            part = location_obj.get(key)
            if isinstance(part, dict):
                name = part.get("name")
                if name:
                    location_parts.append(name)

        location = Location(
            name=" , ".join(location_parts) if location_parts else "Unknown",
            coordinates=coordinates,
        )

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

        details_raw = data.get("details", {})
        completion_raw = details_raw.get("completion_details", {})
        area_raw = data.get("area", {})
        area_val = area_raw.get("built_up")
        area_unit = area_raw.get("unit", "")

        # Format completion date as "QX YYYY" or "N/A"
        raw_date = completion_raw.get("completion_date")
        try:
            parsed_date = (
                datetime.strptime(raw_date, "%Y-%m-%d %H:%M:%S") if raw_date else None
            )
            if parsed_date:
                month = parsed_date.month
                quarter = (month - 1) // 3 + 1
                formatted_date = f"Q{quarter} {parsed_date.year}"
            else:
                formatted_date = "N/A"
        except Exception:
            formatted_date = "N/A"

        details = PropertyDetails(
            bedrooms=details_raw.get("bedrooms") or None,
            bathrooms=details_raw.get("bathrooms") or None,
            area=f"{int(float(area_val))} {area_unit}".strip() if area_val else None,
            completion_date=formatted_date,
        )

        floor_plan_url = None
        floor_plan_obj = data.get("floor_plan", {})
        if floor_plan_obj:
            images_2d = floor_plan_obj.get("2d_images", [])
            if images_2d and isinstance(images_2d, list):
                floor_plan_url = images_2d[0]

        return PropertyRequest(
            title=title,
            price=price,
            location=location,
            features=features,
            hero_image_url=hero_image_url,
            description=description,
            distances=None,
            amenities=None,
            image_urls=image_urls,
            contact=None,
            details=details,
            floor_plan_url=floor_plan_url,
        )

    def _extract_property_id(self, url: str) -> str:
        match = re.search(r"details-(\d+)\.html", url)
        return match.group(1) if match else None
