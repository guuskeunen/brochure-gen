"""Central configuration. Every external key is optional: features that need a
missing key are switched off and reported via /api/config instead of crashing
the server on startup."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent

PAGE_WIDTH = 794  # A4 portrait at 96 dpi, in CSS pixels
PAGE_HEIGHT = 1123
MAX_IMAGE_WIDTH = 1600  # ~2x the page width: crisp in print and on retina screens

CACHE_DIR = Path(os.getenv("BROCHURE_CACHE_DIR", ROOT_DIR / ".cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Write the last rendered brochure HTML to disk for inspection.
DEBUG_HTML_PATH = os.getenv("DEBUG_HTML_PATH", str(ROOT_DIR / "debug.html"))

# --- AI copywriting (optional) ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# --- Listing sources (optional) ---
REELLY_API_KEY = os.getenv("REELLY_API_KEY")
REELLY_API_BASE = os.getenv(
    "REELLY_API_BASE", "https://api-reelly.up.railway.app/api/v2/clients"
).rstrip("/")

BAYUT_API_KEY = os.getenv("BAYUT_API_KEY")  # RapidAPI key
# Host of the Bayut API you are subscribed to on RapidAPI, e.g. bayut10.p.rapidapi.com
BAYUT_API_HOST = os.getenv("BAYUT_API_HOST", "bayut10.p.rapidapi.com")
# Path of the "listing details" endpoint and the query parameter carrying the id.
BAYUT_DETAILS_PATH = os.getenv("BAYUT_DETAILS_PATH", "/details")
BAYUT_ID_PARAM = os.getenv("BAYUT_ID_PARAM", "externalId")

# --- Maps (optional; falls back to OpenStreetMap tiles) ---
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY") or os.getenv(
    "GOOGLE_MAPS_EMBED_API_KEY"
)

CORS_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]

HTTP_USER_AGENT = os.getenv("HTTP_USER_AGENT", "brochure-gen/1.0")
