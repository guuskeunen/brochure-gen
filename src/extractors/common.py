"""Small helpers shared by the listing extractors."""

import re
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

import requests
from fastapi import HTTPException

SQM_TO_SQFT = 10.7639


def first(*values: Any) -> Any:
    """Return the first value that is not None or empty."""
    for v in values:
        if v not in (None, "", [], {}):
            return v
    return None


def dig(obj: Any, *path: Any) -> Any:
    """Safely walk nested dicts/lists: dig(d, "a", 0, "b")."""
    for key in path:
        if isinstance(obj, dict):
            obj = obj.get(key)
        elif isinstance(obj, list) and isinstance(key, int) and -len(obj) <= key < len(obj):
            obj = obj[key]
        else:
            return None
    return obj


def dedupe(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if not item:
            continue
        item = item.strip()
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            out.append(item)
    return out


def to_number(value: Any) -> Optional[float]:
    try:
        return float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None


def format_price(amount: Any, currency: str = "AED", prefix: str = "") -> str:
    number = to_number(amount)
    if not number:
        return ""
    return f"{prefix}{currency} {int(round(number)):,}".strip()


def format_area(value: Any, unit: str = "sqft") -> Optional[str]:
    number = to_number(value)
    if not number:
        return None
    return f"{int(round(number)):,} {unit}"


def to_quarter(value: Any) -> Optional[str]:
    """'2027-06-30T00:00:00', '2025-06-29 20:00:00' or epoch seconds -> 'Q2 2027'."""
    if value in (None, ""):
        return None
    dt: Optional[datetime] = None
    if isinstance(value, (int, float)):
        dt = datetime.fromtimestamp(value, tz=timezone.utc)
    else:
        text = str(value).strip()
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
                try:
                    dt = datetime.strptime(text, fmt)
                    break
                except ValueError:
                    continue
    if dt is None:
        return None
    return f"Q{(dt.month - 1) // 3 + 1} {dt.year}"


def first_sentences(text: str, max_chars: int = 420) -> str:
    """Trim long marketing copy to whole sentences that fit the layout."""
    text = re.sub(r"\s+", " ", strip_markdown(text or "")).strip()
    if len(text) <= max_chars:
        return text
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = ""
    for s in sentences:
        if len(out) + len(s) + 1 > max_chars:
            break
        out = f"{out} {s}".strip()
    return out or text[:max_chars].rsplit(" ", 1)[0] + "…"


def strip_markdown(text: str) -> str:
    text = re.sub(r"^#{1,6}\s+.*$", "", text, flags=re.MULTILINE)  # drop headings
    text = re.sub(r"[*_`>]+", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def whatsapp_link(number: Any) -> Optional[str]:
    digits = re.sub(r"\D", "", str(number or ""))
    return f"https://wa.me/{digits}" if digits else None


def get_json(url: str, *, source: str, **kwargs) -> Any:
    """GET a JSON API and turn failures into clear HTTP errors for the UI."""
    try:
        resp = requests.get(url, timeout=20, **kwargs)
    except requests.RequestException as e:
        raise HTTPException(502, f"{source}: could not reach the API ({e.__class__.__name__}).")

    if resp.status_code in (401, 403):
        raise HTTPException(
            502, f"{source}: the API rejected the key (HTTP {resp.status_code}). Check your .env."
        )
    if resp.status_code == 404:
        raise HTTPException(404, f"{source}: listing not found.")
    if resp.status_code == 429:
        raise HTTPException(429, f"{source}: API rate limit reached, try again later.")
    if not resp.ok:
        raise HTTPException(502, f"{source}: API error HTTP {resp.status_code}: {resp.text[:200]}")
    try:
        return resp.json()
    except ValueError:
        raise HTTPException(502, f"{source}: the API did not return JSON.")
