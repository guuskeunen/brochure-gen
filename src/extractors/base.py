"""Pick the right extractor for a listing URL."""

from typing import Protocol

from fastapi import HTTPException

from src.extractors.bayut import BayutExtractor
from src.extractors.generic import GenericExtractor
from src.extractors.reelly import ReellyExtractor
from src.shared_models import Listing


class Extractor(Protocol):
    name: str

    @staticmethod
    def matches(url: str) -> bool: ...

    @staticmethod
    def available() -> bool: ...

    def extract(self, url: str) -> Listing: ...


# Order matters: specific sources first, the generic page reader last.
EXTRACTORS: list[type[Extractor]] = [BayutExtractor, ReellyExtractor, GenericExtractor]


def get_extractor_for_url(url: str) -> Extractor:
    url = (url or "").strip()
    for extractor in EXTRACTORS:
        if extractor.matches(url):
            return extractor()
    raise HTTPException(400, "Paste a full listing link starting with https://")


def extract_listing(url: str) -> Listing:
    return get_extractor_for_url(url).extract(url.strip())
