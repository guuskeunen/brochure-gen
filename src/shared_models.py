from typing import List, Optional
from pydantic import BaseModel


class ContactInfo(BaseModel):
    name: Optional[str]
    phone: Optional[str]
    email: Optional[str]


class PropertyRequest(BaseModel):
    title: str
    price: str
    location: str
    features: Optional[List[str]] = None
    hero_image_url: Optional[str] = None
    brochure_text: Optional[str] = None
    distances: Optional[List[dict]] = None
    amenities: Optional[List[dict]] = None
    interior_image_urls: Optional[List[str]] = None
    contact: Optional[ContactInfo] = None
