"""Bayut listings via a RapidAPI Bayut API.

Bayut's own site sits behind a bot challenge, so listing data comes from a
RapidAPI provider. Providers return one of two shapes, and `parse_bayut` reads
both:

* "snake" shape (see examples/bayut_listing.json): media.photos, details.bedrooms,
  area.built_up, location.{city,community,...}, agent.contact, ...
* "camel" shape, mirroring Bayut's internal index (bayut10/bayut14 hosts):
  photos[], coverPhoto, rooms, baths, area (sqm), geography, location[] ...
"""

import re
from typing import Any, Optional

from fastapi import HTTPException

from src.config import BAYUT_API_HOST, BAYUT_API_KEY, BAYUT_DETAILS_PATH, BAYUT_ID_PARAM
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
    whatsapp_link,
)
from src.shared_models import (
    ContactInfo,
    Coordinates,
    Listing,
    Location,
    PaymentStep,
    PropertyDetails,
)

BAYUT_THUMBNAIL = "https://images.bayut.com/thumbnails/{id}-800x600.jpeg"


def bayut_listing_id(url: str) -> Optional[str]:
    match = re.search(r"details-(\d+)\.html", url)
    if match:
        return match.group(1)
    url = url.strip()
    return url if url.isdigit() else None


class BayutExtractor:
    name = "Bayut"

    @staticmethod
    def matches(url: str) -> bool:
        return "bayut." in url.lower() or url.strip().isdigit()

    @staticmethod
    def available() -> bool:
        return bool(BAYUT_API_KEY)

    def extract(self, url: str) -> Listing:
        listing_id = bayut_listing_id(url)
        if not listing_id:
            raise HTTPException(
                400, "That doesn't look like a Bayut listing link (…/property/details-123.html)."
            )
        if not BAYUT_API_KEY:
            raise HTTPException(
                503, "Bayut import needs BAYUT_API_KEY (RapidAPI) in .env. Try the demo listing instead."
            )

        payload = get_json(
            f"https://{BAYUT_API_HOST}{BAYUT_DETAILS_PATH}",
            source=self.name,
            params={BAYUT_ID_PARAM: listing_id},
            headers={"x-rapidapi-key": BAYUT_API_KEY, "x-rapidapi-host": BAYUT_API_HOST},
        )
        # Providers wrap the listing in different envelopes.
        data = first(dig(payload, "data"), dig(payload, "result"), payload)
        if isinstance(data, list):
            data = data[0] if data else None
        if not isinstance(data, dict) or not first(data.get("title"), data.get("price")):
            raise HTTPException(502, "Bayut: unexpected API response, no listing found in it.")

        listing = parse_bayut(data)
        listing.source_url = url
        return listing


# ---------------------------------------------------------------- parsing


def parse_bayut(data: dict) -> Listing:
    is_rent = "rent" in str(data.get("purpose", "")).lower()
    price = format_price(first(data.get("price"), data.get("priceValue")), "AED")
    if price and is_rent:
        freq = first(data.get("rentFrequency"), data.get("rent_frequency"), "year")
        price = f"{price} / {freq}"

    return Listing(
        source="bayut",
        source_url=first(dig(data, "meta", "url"), data.get("url")),
        title=str(first(data.get("title"), data.get("title_l1"), "")).strip(),
        price=price,
        location=_location(data),
        description=first_sentences(first(data.get("description"), data.get("description_l1"), "")),
        features=_amenities(data),
        image_urls=_photos(data),
        floor_plan_url=_floor_plan(data),
        details=_details(data),
        payment_plan=_payment_plan(data),
        listed_contact=_contact(data),
    )


def _photo_url(photo: Any) -> Optional[str]:
    if isinstance(photo, str):
        return photo if photo.startswith("http") else None
    if isinstance(photo, dict):
        url = first(photo.get("url"), photo.get("original_url"), photo.get("src"))
        if url:
            return url
        if photo.get("id"):
            return BAYUT_THUMBNAIL.format(id=photo["id"])
    return None


def _photos(data: dict) -> list[str]:
    candidates = [
        dig(data, "media", "cover_photo"),
        data.get("coverPhoto"),
        data.get("cover_photo"),
    ]
    photos = first(dig(data, "media", "photos"), data.get("photos"), data.get("images")) or []
    candidates.extend(photos if isinstance(photos, list) else [])
    return dedupe(u for u in map(_photo_url, candidates) if u)


def _location(data: dict) -> Location:
    loc = data.get("location")
    names: list[str] = []
    coords = Coordinates()

    if isinstance(loc, dict):  # snake shape
        for key in ("cluster", "community", "city"):
            name = dig(loc, key, "name")
            if name:
                names.append(name)
        coords = Coordinates(
            lat=to_number(dig(loc, "coordinates", "lat")),
            lng=to_number(dig(loc, "coordinates", "lng")),
        )
    elif isinstance(loc, list):  # camel shape: country -> city -> community -> ...
        hierarchy = [first(i.get("name"), i.get("name_l1")) for i in loc if isinstance(i, dict)]
        hierarchy = [n for n in hierarchy if n][1:]  # drop the country
        names = list(reversed(hierarchy))[:3]

    geo = first(data.get("geography"), data.get("geolocation"))
    if isinstance(geo, dict) and coords.lat is None:
        coords = Coordinates(
            lat=to_number(first(geo.get("lat"), geo.get("latitude"))),
            lng=to_number(first(geo.get("lng"), geo.get("lon"), geo.get("longitude"))),
        )

    return Location(
        name=", ".join(dedupe(names)) or None,
        coordinates=coords if coords.lat is not None and coords.lng is not None else None,
    )


def _details(data: dict) -> PropertyDetails:
    details = data.get("details") if isinstance(data.get("details"), dict) else {}

    bedrooms = first(details.get("bedrooms"), data.get("rooms"), data.get("bedrooms"))
    if bedrooms == 0:
        bedrooms = "Studio"

    area_obj = data.get("area")
    if isinstance(area_obj, dict):  # snake shape, already in the listed unit
        area = format_area(first(area_obj.get("built_up"), area_obj.get("plot")), area_obj.get("unit") or "sqft")
    else:  # camel shape: Bayut stores square metres
        sqm = to_number(area_obj)
        area = format_area(sqm * SQM_TO_SQFT, "sqft") if sqm else None

    status = str(first(details.get("completion_status"), data.get("completionStatus"), "")).lower()
    completion = to_quarter(
        first(
            dig(details, "completion_details", "completion_date"),
            dig(data, "completionDetails", "completionDate"),
            data.get("completionDate"),
        )
    )
    if status in ("completed", "ready"):
        completion = "Ready"

    prop_type = first(
        dig(data, "type", "sub"),
        dig(data, "category", -1, "name") if isinstance(data.get("category"), list) else None,
    )

    return PropertyDetails(
        bedrooms=bedrooms,
        bathrooms=first(details.get("bathrooms"), data.get("baths"), data.get("bathrooms")),
        area=area,
        completion_date=completion,
        property_type=prop_type,
    )


def _amenities(data: dict) -> list[str]:
    items: list[str] = []
    raw = first(data.get("amenities"), data.get("amenities_l1")) or []
    for group in raw if isinstance(raw, list) else []:
        if isinstance(group, str):
            items.append(group)
        elif isinstance(group, dict):
            sub = first(group.get("items"), group.get("amenities"), group.get("list")) or []
            for item in sub:
                if isinstance(item, str):
                    items.append(item)
                elif isinstance(item, dict):
                    items.append(first(item.get("text"), item.get("name"), ""))
    if dig(data, "details", "is_furnished") or str(data.get("furnishingStatus")).lower() == "furnished":
        items.append("Furnished")
    return dedupe(items)


def _floor_plan(data: dict) -> Optional[str]:
    fp = first(data.get("floor_plan"), data.get("floorPlan"), data.get("floorPlans"))
    if isinstance(fp, list):
        fp = fp[0] if fp else None
    if isinstance(fp, dict):
        images = first(fp.get("2d_images"), fp.get("images"), fp.get("urls"))
        if isinstance(images, list) and images:
            return _photo_url(images[0])
        return _photo_url(fp)
    return None


def _payment_plan(data: dict) -> list[PaymentStep]:
    plan = dig(data, "payment_plans", 0)
    if not isinstance(plan, dict):
        return []
    steps: list[PaymentStep] = []

    def add(entry: Any, fallback: str) -> None:
        if isinstance(entry, dict) and entry.get("percent"):
            steps.append(
                PaymentStep(title=f"{entry['percent']:g}%", detail=entry.get("description") or fallback)
            )

    add(plan.get("down_payment"), "Down payment")
    for entry in plan.get("pre_handover") or []:
        add(entry, "During construction")
    add(plan.get("handover"), "On handover")
    for entry in plan.get("post_handover") or []:
        add(entry, "Post handover")
    return steps


def _contact(data: dict) -> Optional[ContactInfo]:
    agent = data.get("agent") if isinstance(data.get("agent"), dict) else {}
    agency = data.get("agency") if isinstance(data.get("agency"), dict) else {}
    phone_obj = first(dig(agent, "contact"), data.get("phoneNumber")) or {}

    phone = first(phone_obj.get("mobile"), phone_obj.get("phone")) if isinstance(phone_obj, dict) else None
    whatsapp = phone_obj.get("whatsapp") if isinstance(phone_obj, dict) else None
    contact = ContactInfo(
        name=first(agent.get("name"), data.get("contactName")),
        phone=phone,
        whatsapp_link=whatsapp_link(whatsapp or phone),
        agency_name=agency.get("name"),
        agency_logo=first(agency.get("logo_url"), dig(agency, "logo", "url")),
    )
    return contact if contact.name or contact.agency_name else None
