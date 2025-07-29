# render_pages/utils.py
from jinja2 import Environment, FileSystemLoader
import os
import requests
from functools import lru_cache

TEMPLATES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../templates"))


def get_fresh_env() -> Environment:
    """Return a fresh, uncached Jinja2 environment."""
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))
    env.globals["get_icon"] = get_svg_icon  # 🔥 Add this
    return env


def render_page(template_name: str, context: dict) -> str:
    """Render a Jinja2 template with isolated context."""
    env = get_fresh_env()
    return env.get_template(template_name).render(context)


def render_page_with_layout(
    template_name: str,
    context: dict,
    brand_color: str = "#000000",
) -> str:
    """Render a page with shared layout and brand color."""
    base_context = {
        "brand_color": brand_color,
    }
    env = get_fresh_env()
    return env.get_template(template_name).render(**base_context, **context)


@lru_cache(maxsize=100)
def get_svg_icon(name: str) -> str:
    """Fetch inline SVG from Iconify and cache result."""
    try:
        url = f"https://api.iconify.design/{name}.svg"
        res = requests.get(url, timeout=5)
        res.raise_for_status()
        return res.text
    except requests.RequestException:
        return f"<!-- Icon fetch failed: {name} -->"
