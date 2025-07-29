from typing import List

# list of amenities that are considered high priority
DEFAULT_PRIORITY = [
    "pool",
    "swimming pool",
    "gym",
    "balcony",
    "cctv",
    "parking",
    "security",
    "barbecue",
    "barbeque",
    "barbecue area",
    "barbeque area",
    "garden",
    "lobby",
    "furnished",
    "air-condition",
    "reception",
]


def select_top_amenities(amenities: List[str], max_count: int = 6) -> List[str]:
    if not amenities:
        return []

    scored = sorted(
        amenities,
        key=lambda x: sum(kw in x.lower() for kw in DEFAULT_PRIORITY),
        reverse=True,
    )

    seen = set()
    unique = [a for a in scored if not (a.lower() in seen or seen.add(a.lower()))]

    return unique[:max_count]
