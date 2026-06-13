# config.py

import os
from dotenv import load_dotenv

PAGE_WIDTH = 640  # Width of the PDF page in pixels
MAX_PAGE_WIDTH = PAGE_WIDTH + 200  # or PAGE_WIDTH + some margin

# Load variables from .env into environment
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

REELLY_API_KEY = os.getenv("REELLY_API_KEY")
if not REELLY_API_KEY:
    raise ValueError("REELLY_API_KEY is not set in environment or .env")

REELLY_HEADERS = {
    "accept": "application/json",
    "X-API-Key": REELLY_API_KEY,
}

BAYUT_API_KEY = os.getenv("BAYUT_API_KEY")
if not BAYUT_API_KEY:
    raise ValueError("BAYUT_API_KEY is not set in environment or .env")

# BAYUT_API_HOST = "bayut-api1.p.rapidapi.com"
# 👇 default to Bayut10 host (matches your working snippet)
BAYUT_API_HOST = "bayut10.p.rapidapi.com"
BAYUT_BASE_URL = f"https://{BAYUT_API_HOST}"

BAYUT_HEADERS = {
    "x-rapidapi-key": BAYUT_API_KEY,
    "x-rapidapi-host": BAYUT_API_HOST,
}

GOOGLE_FONTS_API_KEY = os.getenv("GOOGLE_FONTS_API_KEY")
if not GOOGLE_FONTS_API_KEY:
    raise ValueError("GOOGLE_FONTS_API_KEY is not set in environment or .env")

GOOGLE_MAPS_EMBED_API_KEY = os.getenv("GOOGLE_MAPS_EMBED_API_KEY")
if not GOOGLE_MAPS_EMBED_API_KEY:
    raise ValueError("GOOGLE_MAPS_EMBED_API_KEY is not set in environment or .env")
