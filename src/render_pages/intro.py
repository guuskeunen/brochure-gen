from .jinja_env import jinja_env
from pathlib import Path
from ..utils import FONT_STACK


def render_intro_page(title, features, hero_image_url, brochure_text):
    font_path = (
        Path(__file__).parent.parent.parent
        / "fonts"
        / "roboto"
        / "static"
        / "Roboto-Regular.ttf"
    )

    template = jinja_env.get_template("intro_page.html.j2")
    return template.render(
        title=title,
        features=features,
        hero_image_url=hero_image_url,
        brochure_text=brochure_text,
        font_stack=FONT_STACK,
        font_path=font_path.resolve().as_uri(),
    )
