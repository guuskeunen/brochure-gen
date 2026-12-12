"""Reelly off-plan projects via the Reelly client API.

Any Reelly link that contains the numeric project id works, e.g.
https://soft.reelly.io/projects/2127 or the API URL itself.
"""

import re
from typing import Any, Optional

from fastapi import HTTPException

from src.config import REELLY_API_BASE, REELLY_API_KEY
from src.extractors.common import (
    SQM_TO_SQFT,
    dedupe,
    dig,
    first,
    first_sentences,
    format_area,
    format_price,
    get_json,
    to_number,
    to_quarter,
)
from src.shared_models import (
    ContactInfo,
    Coordinates,
    Distance,
    Listing,
    Location,
    PaymentStep,
    PropertyDetails,
)


def reelly_project_id(url: str) -> Optional[str]:
    numbers = re.findall(r"/(\d+)(?=[/?#]|$)", url)
    return numbers[-1] if numbers else None


class ReellyExtractor:
    name = "Reelly"

    @staticmethod
    def matches(url: str) -> bool:
        url = url.lower()
        return "reelly" in url

    @staticmethod
    def available() -> bool:
        return bool(REELLY_API_KEY)

    def extract(self, url: str) -> Listing:
        project_id = reelly_project_id(url)
        if not project_id:
            raise HTTPException(400, "Couldn't find a project id in that Reelly link.")
        if not REELLY_API_KEY:
            raise HTTPException(503, "Reelly import needs REELLY_API_KEY in .env.")

        data = get_json(
            f"{REELLY_API_BASE}/projects/{project_id}",
            source=self.name,
            headers={"accept": "application/json", "X-API-Key": REELLY_API_KEY},
        )
        if not isinstance(data, dict) or not data.get("name"):
            raise HTTPException(502, "Reelly: unexpected API response.")
        listing = parse_reelly(data)
        listing.source_url = url
        return listing


def parse_reelly(data: dict) -> Listing:
    currency = data.get("price_currency") or "AED"
    unit_blocks = [b for b in data.get("unit_blocks") or [] if isinstance(b, dict)]

    min_price = first(
        data.get("min_price"),
        min((to_number(b.get("units_price_from")) or 0 for b in unit_blocks), default=None) or None,
    )
    price = format_price(min_price, currency, prefix="From ") if min_price else "Price on request"

    images = [
        dig(img, "url")
        for key in ("architecture", "interior", "lobby")
        for img in data.get(key) or []
    ]

    facilities = [f.get("name", "") for f in data.get("facilities") or [] if isinstance(f, dict)]
    if data.get("furnishing") and str(data["furnishing"]).lower() not in ("no", "none", "unfurnished"):
        facilities.append(f"Furnishing: {data['furnishing']}")

    return Listing(
        source="reelly",
        title=data.get("name", ""),
        price=price,
        location=_location(data),
        description=first_sentences(first(data.get("short_description"), data.get("overview"), "")),
        features=dedupe(facilities),
        image_urls=dedupe(u for u in images if u),
        details=_details(data, unit_blocks),
        distances=[
            Distance(name=p["name"], distance=f"{p['distance_km']:g} km")
            for p in data.get("map_points") or []
            if isinstance(p, dict) and p.get("name") and p.get("distance_km") is not None
        ],
        payment_plan=_payment_plan(data),
        listed_contact=_developer(data),
    )


def _location(data: dict) -> Location:
    coords = None
    raw = data.get("coordinates")
    if isinstance(raw, str) and "," in raw:
        lat, lng = (to_number(p) for p in raw.split(",", 1))
        if lat is not None and lng is not None:
            coords = Coordinates(lat=lat, lng=lng)
    name = ", ".join(n for n in (data.get("area"), data.get("city") or "Dubai") if n)
    return Location(name=name or None, coordinates=coords)


def _bedroom_label(block_name: str) -> Optional[float]:
    name = block_name.lower().replace(",", ".")
    if "studio" in name:
        return 0
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:bed|br)", name)
    return float(match.group(1)) if match else None


def _details(data: dict, unit_blocks: list[dict]) -> PropertyDetails:
    beds = sorted(b for b in (_bedroom_label(u.get("name", "")) for u in unit_blocks) if b is not None)
    bedrooms = None
    if beds:
        fmt = lambda b: "Studio" if b == 0 else f"{b:g}"
        bedrooms = fmt(beds[0]) if beds[0] == beds[-1] else f"{fmt(beds[0])} – {fmt(beds[-1])}"

    sizes = [to_number(u.get("units_area_from_m2")) for u in unit_blocks]
    sizes = [s for s in sizes if s]
    area = None
    if data.get("min_area"):
        area = format_area(data["min_area"], data.get("area_unit") or "sqft")
    elif sizes:
        area = format_area(min(sizes) * SQM_TO_SQFT, "sqft")
    if area:
        area = f"From {area}"

    return PropertyDetails(
        bedrooms=bedrooms,
        area=area,
        completion_date=to_quarter(data.get("completion_datetime")),
        property_type=dig(unit_blocks, 0, "normalized_type"),
    )


def _payment_plan(data: dict) -> list[PaymentStep]:
    payments = dig(data, "payment_plans", 0, "Payments") or []
    steps = []
    for group in payments:
        for p in group if isinstance(group, list) else [group]:
            if isinstance(p, dict) and p.get("Percent_of_payment"):
                steps.append(
                    PaymentStep(title=f"{p['Percent_of_payment']}%", detail=p.get("Payment_time") or "")
                )
    return steps


def _developer(data: dict) -> Optional[ContactInfo]:
    dev: Any = data.get("developer_data")
    if not isinstance(dev, dict):
        return None
    return ContactInfo(
        agency_name=dev.get("name"),
        agency_logo=dig(dev, "logo_image", 0, "url") or dig(dev, "logo_image", "url"),
        agency_website=dev.get("website"),
        email=dev.get("email"),
    )
