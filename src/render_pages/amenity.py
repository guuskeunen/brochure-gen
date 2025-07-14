from .jinja_env import jinja_env
from ..utils import FONT_STACK


def render_amenity_page(image_url, title):
    template = jinja_env.get_template("amenity_page.html.j2")
    return template.render(image_url=image_url, title=title, font_stack=FONT_STACK)
