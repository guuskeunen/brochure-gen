from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ContactInfo(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    whatsapp_link: Optional[str] = None
    email: Optional[str] = None
    headshot: Optional[str] = None  # URL or data URI
    agency_name: Optional[str] = None
    agency_logo: Optional[str] = None  # URL or data URI
    agency_website: Optional[str] = None


class PropertyDetails(BaseModel):
    # Free text so ranges ("Studio – 2.5") and half rooms ("1.5") fit.
    bedrooms: Optional[str] = None
    bathrooms: Optional[str] = None
    area: Optional[str] = None  # human readable, e.g. "863 sqft"
    completion_date: Optional[str] = None  # e.g. "Q2 2027" or "Ready"
    property_type: Optional[str] = None

    @field_validator("bedrooms", "bathrooms", mode="before")
    @classmethod
    def _number_to_text(cls, v):
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        return None if v in (None, "") else str(v)


class Coordinates(BaseModel):
    lat: Optional[float] = None
    lng: Optional[float] = None


class Location(BaseModel):
    name: Optional[str] = None  # e.g. "Al Serh Residences 11, JVC, Dubai"
    coordinates: Optional[Coordinates] = None


class Distance(BaseModel):
    name: str
    distance: str


class PaymentStep(BaseModel):
    title: str
    detail: str


class Listing(BaseModel):
    """Normalized property data, independent of where it came from."""

    source: str = "manual"
    source_url: Optional[str] = None
    title: str = ""
    price: str = ""
    location: Location = Field(default_factory=Location)
    description: str = ""
    features: List[str] = Field(default_factory=list)
    image_urls: List[str] = Field(default_factory=list)
    floor_plan_url: Optional[str] = None
    details: PropertyDetails = Field(default_factory=PropertyDetails)
    distances: List[Distance] = Field(default_factory=list)
    payment_plan: List[PaymentStep] = Field(default_factory=list)
    # Agent/agency as listed at the source; the UI may offer to prefill with it.
    listed_contact: Optional[ContactInfo] = None


class BrochureOptions(BaseModel):
    brand_color: str = "#1F3A5F"
    font_name: str = "Playfair Display"
    body_font_name: str = "Inter"
    hero_image_url: Optional[str] = None  # None: pick the best image automatically
    tagline: Optional[str] = None  # short line above the title, e.g. location
    cta_text: str = "Book your private viewing"
    feature_agent: bool = False  # larger agent photo and name on the cover
    show_map: bool = True
    show_floor_plan: bool = True
    show_payment_plan: bool = True
    watermark: bool = True


class BrochureRequest(BaseModel):
    listing: Listing
    contact: ContactInfo = Field(default_factory=ContactInfo)
    options: BrochureOptions = Field(default_factory=BrochureOptions)


class ExtractRequest(BaseModel):
    url: str


class EnhanceResponse(BaseModel):
    title: str
    tagline: str
    description: str
