# config.py

import os
from dotenv import load_dotenv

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
