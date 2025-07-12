from .jinja_env import jinja_env
from ..utils import FONT_STACK


def render_distance_page(distances, background_image_url):
    template = jinja_env.get_template("distance_page.html.j2")
    return template.render(
        distances=distances,
        background_image_url=background_image_url,
        font_stack=FONT_STACK,
    )
