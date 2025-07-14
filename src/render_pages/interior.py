from .jinja_env import jinja_env
from ..utils import FONT_STACK


def render_interior_page(image_url):
    template = jinja_env.get_template("interior_page.html.j2")
    return template.render(image_url=image_url, font_stack=FONT_STACK)
