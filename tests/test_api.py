"""End-to-end through the API. Needs network for images/tiles (cached afterwards)."""

from fastapi.testclient import TestClient

from src.brochure import palette
from src.copywriter import fallback_copy
from src.main import app

client = TestClient(app)


def test_config_and_demo():
    cfg = client.get("/api/config").json()
    assert "Bayut" in cfg["sources"]
    demo = client.get("/api/demo").json()
    assert demo["title"] and len(demo["image_urls"]) >= 5


def test_fallback_copy_strips_fluff():
    demo = client.get("/api/demo").json()
    from src.shared_models import Listing

    copy = fallback_copy(Listing(**demo))
    assert copy.title == "Contemporary Beachfront Villa"
    assert copy.tagline == "Palm Jumeirah, Dubai"


def test_palette_contrast():
    assert palette("#111111")["on_brand"] == "#ffffff"
    assert palette("#f5e6c8")["on_brand"] == "#111111"
    assert palette("not-a-colour")["brand"] == "#1f3a5f"


def test_preview_and_pdf():
    demo = client.get("/api/demo").json()
    body = {
        "listing": demo,
        "contact": demo["listed_contact"],
        "options": {"brand_color": "#0f766e"},
    }
    html = client.post("/api/preview", json=body)
    assert html.status_code == 200, html.text[:500]
    assert "Contemporary Beachfront Villa" in html.text
    assert html.text.count('class="page') == 3  # cover, details, payment plan
    assert "<svg" in html.text  # icons resolved

    pdf = client.post("/api/pdf", json=body)
    assert pdf.status_code == 200, pdf.text[:500]
    assert pdf.content.startswith(b"%PDF")
