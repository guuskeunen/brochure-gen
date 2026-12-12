import json
from pathlib import Path

import pytest
from fastapi import HTTPException

from src.extractors.bayut import BayutExtractor, bayut_listing_id, parse_bayut
from src.extractors.base import get_extractor_for_url
from src.extractors.generic import GenericExtractor
from src.extractors.reelly import ReellyExtractor, parse_reelly, reelly_project_id

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text())


def test_bayut_snake_shape():
    listing = parse_bayut(load("bayut_listing.json"))
    assert listing.title.startswith("Fully Furnished")
    assert listing.price == "AED 1,310,000"
    assert listing.details.bedrooms == "1"
    assert listing.details.bathrooms == "1"
    assert listing.details.area == "863 sqft"
    assert listing.details.completion_date == "Q2 2025"
    assert listing.details.property_type == "Apartments"
    assert listing.location.name == "Al Serh Residences 11, Jumeirah Village Circle (JVC), Dubai"
    assert listing.location.coordinates.lat == pytest.approx(25.068, abs=1e-3)
    assert listing.image_urls[0].startswith("https://bayut-production")
    assert listing.floor_plan_url.endswith("73152327-800x600.jpeg")
    assert [s.title for s in listing.payment_plan] == ["20%", "2%", "70%", "5%"]
    assert listing.listed_contact.name == "Dainius Gudauskas"
    assert listing.listed_contact.whatsapp_link == "https://wa.me/971545695868"


def test_bayut_camel_shape():
    listing = parse_bayut(
        {
            "title": "Sea view 2BR",
            "price": 2500000,
            "purpose": "for-sale",
            "rooms": 2,
            "baths": 3,
            "area": 120.5,  # square metres
            "coverPhoto": {"id": 111, "url": "https://img/cover.jpg"},
            "photos": [{"id": 111, "url": "https://img/cover.jpg"}, {"id": 222}],
            "geography": {"lat": 25.1, "lng": 55.2},
            "location": [{"name": "UAE"}, {"name": "Dubai"}, {"name": "Dubai Marina"}, {"name": "Marina Gate"}],
            "amenities": [{"text": "Features", "amenities": [{"text": "Balcony"}, {"text": "Pool"}]}],
            "contactName": "Jane Agent",
            "phoneNumber": {"mobile": "+971500000000", "whatsapp": "+971500000001"},
            "agency": {"name": "Acme", "logo": {"url": "https://img/logo.png"}},
            "completionStatus": "completed",
        }
    )
    assert listing.details.area == "1,297 sqft"
    assert listing.details.bedrooms == "2"
    assert listing.details.completion_date == "Ready"
    assert listing.location.name == "Marina Gate, Dubai Marina, Dubai"
    assert listing.image_urls == ["https://img/cover.jpg", "https://images.bayut.com/thumbnails/222-800x600.jpeg"]
    assert listing.features == ["Balcony", "Pool"]
    assert listing.listed_contact.agency_logo == "https://img/logo.png"


def test_reelly_project():
    listing = parse_reelly(load("reelly_project.json"))
    assert listing.title == "TETR1S Tower"
    assert listing.price == "From AED 809,052"
    assert listing.details.bedrooms == "Studio – 2.5"
    assert listing.details.completion_date == "Q2 2027"
    assert listing.location.coordinates.lat == pytest.approx(25.0497, abs=1e-3)
    assert "Infinity Pool" in listing.features
    assert "Outdoor Kids Play Area" in listing.features  # whitespace stripped
    assert len(listing.image_urls) >= 9
    assert listing.distances[0].name == "YAS Community Park JVC"
    assert [s.title for s in listing.payment_plan] == ["10%", "50%", "40%"]
    assert not listing.description.startswith("#")


def test_url_routing_and_ids():
    assert isinstance(get_extractor_for_url("https://www.bayut.com/property/details-11761721.html"), BayutExtractor)
    assert isinstance(get_extractor_for_url("https://soft.reelly.io/projects/2127"), ReellyExtractor)
    assert isinstance(get_extractor_for_url("https://example.com/listing/1"), GenericExtractor)
    assert bayut_listing_id("https://www.bayut.com/property/details-11761721.html") == "11761721"
    assert reelly_project_id("https://soft.reelly.io/projects/2127?tab=units") == "2127"
    with pytest.raises(HTTPException):
        get_extractor_for_url("not a link")
