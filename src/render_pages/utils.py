# render_pages/utils.py
from jinja2 import Environment, FileSystemLoader
import os

TEMPLATES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../templates"))


def get_fresh_env() -> Environment:
    """Return a fresh, uncached Jinja2 environment."""
    return Environment(loader=FileSystemLoader(TEMPLATES_DIR))


def render_page(template_name: str, context: dict) -> str:
    """Render a Jinja2 template with isolated context."""
    env = get_fresh_env()
    return env.get_template(template_name).render(context)
