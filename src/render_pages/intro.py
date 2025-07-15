from src.render_pages.utils import render_page
from ..utils import FONT_STACK


def render_intro_page(
    intro_title, intro_features, intro_image_url, intro_brochure_text
):
    context = {
        "intro_title": intro_title,
        "intro_features": intro_features,
        "intro_image_url": intro_image_url,
        "intro_brochure_text": intro_brochure_text,
        "font_stack": FONT_STACK,
    }
    return render_page("intro_page.html.j2", context)
