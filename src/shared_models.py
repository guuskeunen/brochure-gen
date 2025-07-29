from typing import List, Optional
from pydantic import BaseModel


class ContactInfo(BaseModel):
    name: Optional[str]
    phone: Optional[str]
    whatsapp_link: Optional[str]
    email: Optional[str]
    headshot: Optional[str]
    agency_logo: Optional[str]
    agency_website: Optional[str]


class PropertyDetails(BaseModel):
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    area: Optional[str] = None
    completion_date: Optional[str] = None


class Coordinates(BaseModel):
    lat: Optional[float] = None
    lng: Optional[float] = None


class Location(BaseModel):
    name: Optional[str] = None  # The location string, e.g. "Downtown Dubai"
    coordinates: Optional[Coordinates] = None


class PropertyRequest(BaseModel):
    title: str
    price: str
    location: Optional[Location] = None
    features: Optional[List[str]] = None
    sorted_amenities: Optional[List[str]] = None
    hero_image_url: Optional[str] = None
    description: Optional[str] = None
    distances: Optional[List[dict]] = None
    amenities: Optional[List[dict]] = None
    image_urls: Optional[List[str]] = None
    sorted_image_urls: Optional[List[str]] = None
    contact: Optional[ContactInfo] = None
    font_name: Optional[str] = "Roboto"
    brand_color: Optional[str] = "#000000"  # Default to black
    clean_title: Optional[str] = None
    clean_location: Optional[str] = None
    details: Optional[PropertyDetails] = None
    floor_plan_url: Optional[str] = None
    dark_text: Optional[bool] = None  # True if text should be dark based on brand color
