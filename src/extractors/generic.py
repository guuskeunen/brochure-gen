"""Best-effort import for any listing page that is publicly readable.

Reads schema.org JSON-LD and OpenGraph tags. Sites that block automated access
get a clear error; the user can then fill the listing in by hand.
"""

import json
from typing import Any, Iterable

import requests
from bs4 import BeautifulSoup
from fastapi import HTTPException

from src.config import HTTP_USER_AGENT
from src.extractors.common import dedupe, first, first_sentences, format_price, to_number
from src.shared_models import Coordinates, Listing, Location, PropertyDetails


class GenericExtractor:
    name = "Web page"

    @staticmethod
    def matches(url: str) -> bool:
        return url.lower().startswith(("http://", "https://"))

    @staticmethod
    def available() -> bool:
        return True

    def extract(self, url: str) -> Listing:
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": HTTP_USER_AGENT})
        except requests.RequestException:
            raise HTTPException(502, "Couldn't open that page. Check the link or fill the listing in manually.")
        if not resp.ok or "text/html" not in resp.headers.get("content-type", ""):
            raise HTTPException(
                422,
                f"That site doesn't allow automated reading (HTTP {resp.status_code}). "
                "Fill the listing in manually instead.",
            )

        soup = BeautifulSoup(resp.text, "html.parser")
        nodes = list(_json_ld_nodes(soup))
        meta = lambda prop: (soup.find("meta", property=prop) or soup.find("meta", attrs={"name": prop}) or {}).get("content")

        listing_node = next((n for n in nodes if _is_listing(n)), {})
        offer = listing_node.get("offers") or {}
        if isinstance(offer, list):
            offer = offer[0] if offer else {}
        geo = listing_node.get("geo") or {}
        address = listing_node.get("address") or {}
        if isinstance(address, dict):
            address = ", ".join(
                v for v in (address.get("streetAddress"), address.get("addressLocality"), address.get("addressRegion")) if v
            )

        images = _as_list(listing_node.get("image")) + [
            m.get("content") for m in soup.find_all("meta", property="og:image")
        ]
        images = [i.get("url") if isinstance(i, dict) else i for i in images]

        lat, lng = to_number(geo.get("latitude")), to_number(geo.get("longitude"))
        listing = Listing(
            source="web",
            source_url=url,
            title=first(listing_node.get("name"), meta("og:title"), soup.title.string if soup.title else "") or "",
            price=format_price(offer.get("price"), offer.get("priceCurrency") or "") if offer else "",
            location=Location(
                name=address if isinstance(address, str) and address else None,
                coordinates=Coordinates(lat=lat, lng=lng) if lat is not None and lng is not None else None,
            ),
            description=first_sentences(first(listing_node.get("description"), meta("og:description"), "")),
            image_urls=dedupe(i for i in images if isinstance(i, str) and i.startswith("http")),
            details=PropertyDetails(
                bedrooms=first(listing_node.get("numberOfBedrooms"), listing_node.get("numberOfRooms")),
                bathrooms=first(listing_node.get("numberOfBathroomsTotal")),
            ),
        )
        if not listing.title and not listing.image_urls:
            raise HTTPException(422, "Couldn't find listing data on that page. Fill it in manually.")
        return listing


LISTING_TYPES = {
    "product", "offer", "realestatelisting", "residence", "apartment", "house",
    "singlefamilyresidence", "accommodation", "place", "apartmentcomplex",
}


def _as_list(value: Any) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _is_listing(node: dict) -> bool:
    types = {str(t).lower() for t in _as_list(node.get("@type"))}
    return bool(types & LISTING_TYPES)


def _json_ld_nodes(soup: BeautifulSoup) -> Iterable[dict]:
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except (json.JSONDecodeError, TypeError):
            continue
        stack = _as_list(data)
        while stack:
            node = stack.pop(0)
            if isinstance(node, dict):
                yield node
                stack.extend(_as_list(node.get("@graph")))
                for key in ("mainEntity", "itemOffered", "about"):
                    if isinstance(node.get(key), dict):
                        stack.append(node[key])
