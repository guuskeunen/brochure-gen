from abc import ABC, abstractmethod
from fastapi import HTTPException
from src.extractors.reelly import ReellyExtractor
from src.shared_models import PropertyRequest
from src.extractors.bayut import BayutExtractor


class Extractor(ABC):
    @abstractmethod
    def extract(self, url: str) -> PropertyRequest: ...


def get_extractor_for_url(url: str) -> Extractor:
    url = url.lower()

    if "reelly" in url or "railway" in url:
        return ReellyExtractor()
    if "bayut" in url:
        return BayutExtractor()

    print("🛑 ERROR: Unsupported URL for extraction:", url)
    raise HTTPException(status_code=400, detail="Unsupported source URL")
