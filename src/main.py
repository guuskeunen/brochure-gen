"""PropDeck API: listing link in, print-ready brochure out."""

import json
import re
import traceback

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from src.brochure import render_html, render_pdf
from src.config import CORS_ORIGINS, GOOGLE_MAPS_API_KEY, OPENAI_MODEL, ROOT_DIR
from src.copywriter import ai_available, write_copy
from src.image_utils import to_data_uri
from src.extractors.base import EXTRACTORS, extract_listing
from src.shared_models import BrochureRequest, EnhanceResponse, ExtractRequest, Listing

DEMO_LISTING = ROOT_DIR / "examples" / "demo_listing.json"
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"

app = FastAPI(title="PropDeck API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/config")
def get_config():
    """Which optional features are switched on, so the UI can adapt."""
    return {
        "ai_copy": ai_available(),
        "ai_model": OPENAI_MODEL if ai_available() else None,
        "maps": "google" if GOOGLE_MAPS_API_KEY else "openstreetmap",
        "sources": {e.name: e.available() for e in EXTRACTORS},
    }


@app.get("/api/demo", response_model=Listing)
def get_demo_listing():
    listing = Listing(**json.loads(DEMO_LISTING.read_text()))
    contact = listing.listed_contact
    if contact:
        # Demo images stored next to the demo file are inlined as data URIs.
        for field in ("headshot", "agency_logo"):
            value = getattr(contact, field)
            if value and not value.startswith(("http", "data:")):
                path = DEMO_LISTING.parent / value
                mime = "image/png" if path.suffix == ".png" else "image/jpeg"
                setattr(contact, field, to_data_uri(path.read_bytes(), mime))
    return listing


@app.post("/api/extract", response_model=Listing)
def extract(req: ExtractRequest):
    listing = extract_listing(req.url)
    print(f"📥 Imported '{listing.title}' from {listing.source} ({len(listing.image_urls)} photos)")
    return listing


@app.post("/api/enhance", response_model=EnhanceResponse)
def enhance(listing: Listing):
    try:
        return write_copy(listing)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(502, f"Copywriting failed: {e}")


@app.post("/api/preview", response_class=HTMLResponse)
def preview(req: BrochureRequest):
    return HTMLResponse(_render(req))


@app.post("/api/pdf")
def pdf(req: BrochureRequest):
    html = _render(req)
    try:
        pdf_bytes = render_pdf(html)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, f"PDF rendering failed: {e}")
    slug = re.sub(r"[^a-z0-9]+", "-", req.listing.title.lower()).strip("-")[:60] or "brochure"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{slug}.pdf"'},
    )


def _render(req: BrochureRequest) -> str:
    try:
        return render_html(req)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, f"Rendering failed: {e}")


# Serve the built UI (frontend/dist) from the same server when it exists.
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="ui")
