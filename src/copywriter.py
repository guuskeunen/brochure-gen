"""Brochure copy: a short title, a tagline and a two-sentence description.

Uses OpenAI when OPENAI_API_KEY is set; otherwise falls back to a simple,
deterministic clean-up of the listing's own text.
"""

import json
import re

from src.config import OPENAI_API_KEY, OPENAI_MODEL
from src.extractors.common import first_sentences
from src.shared_models import EnhanceResponse, Listing

FLUFF = re.compile(
    r"\b(high roi|ready soon|investment|hot deal|best price|motivated seller|exclusive|"
    r"brand new|must see|great layout|handover now|vacant|urgent sale)\b",
    re.IGNORECASE,
)

PROMPT = """You write copy for high-end real estate brochures.
Return JSON with exactly these keys:
- "title": the property as a short, attractive headline, max 8 words, no location, no
  marketing fluff ("High ROI", "Ready Soon"), not in all caps.
- "tagline": the location simplified for a headline, max 5 words, e.g. "Palm Jumeirah, Dubai".
- "description": 2 sentences, each 22 words or fewer. Refined, aspirational and concrete;
  no buzzwords, no exaggerated claims, no markdown, straight quotes only.

Property:
- Title: {title}
- Location: {location}
- Type: {type}
- Bedrooms: {bedrooms}
- Size: {area}
- Features: {features}
- Original description: {description}
"""


def ai_available() -> bool:
    return bool(OPENAI_API_KEY)


def write_copy(listing: Listing) -> EnhanceResponse:
    if ai_available():
        return _openai_copy(listing)
    return fallback_copy(listing)


def _openai_copy(listing: Listing) -> EnhanceResponse:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    prompt = PROMPT.format(
        title=listing.title,
        location=listing.location.name or "",
        type=listing.details.property_type or "",
        bedrooms=listing.details.bedrooms or "",
        area=listing.details.area or "",
        features=", ".join(listing.features[:15]),
        description=listing.description[:1500],
    )
    res = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a luxury real estate copywriter. Reply with JSON only."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.6,
    )
    data = json.loads(res.choices[0].message.content or "{}")
    fallback = fallback_copy(listing)
    return EnhanceResponse(
        title=(data.get("title") or fallback.title).strip(),
        tagline=(data.get("tagline") or fallback.tagline).strip(),
        description=(data.get("description") or fallback.description).strip(),
    )


def fallback_copy(listing: Listing) -> EnhanceResponse:
    parts = [p.strip() for p in re.split(r"[|•]", listing.title) if p.strip()]
    parts = [p for p in parts if not FLUFF.fullmatch(p.strip())] or parts or [listing.title]
    title = FLUFF.sub("", parts[0]).strip(" -,")
    if title.isupper():
        title = title.title()

    location_parts = [p.strip() for p in (listing.location.name or "").split(",") if p.strip()]
    tagline = ", ".join(location_parts[-2:]) if location_parts else ""

    return EnhanceResponse(
        title=title or listing.title,
        tagline=tagline,
        description=first_sentences(listing.description, max_chars=300),
    )
