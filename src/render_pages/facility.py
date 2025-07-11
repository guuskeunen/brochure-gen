from .jinja_env import jinja_env
from ..utils import FONT_STACK

# import re


def render_facility_page(image_url, title):
    template = jinja_env.get_template("facility_page.html.j2")
    return template.render(image_url=image_url, title=title, font_stack=FONT_STACK)


# def slugify(text):
#     return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


# def render_facility_page(image_url: str, title: str, is_last: bool = False) -> str:
#     return f"""
#     <html>
#     <head>
#       <style>
#         @page {{ size: A4 landscape; margin: 0; }}
#         html, body {{
#           margin: 0;
#           padding: 0;
#           width: 100%;
#           height: 100%;
#           overflow: hidden;
#           font-family: {FONT_STACK};
#         }}
#       </style>
#     </head>
#     <body>
#       <div style="
#         width: 100%;
#         height: 100%;
#         background: url('{image_url}') center center / cover no-repeat;
#         position: relative;">
#         <div style="
#           position: absolute;
#           bottom: 3rem;
#           right: 3rem;
#           color: white;
#           font-size: 28pt;
#           font-weight: 300;
#           text-transform: uppercase;
#           letter-spacing: 1px;
#           background: rgba(0, 0, 0, 0.3);
#           padding: 1rem 2rem;
#           border-radius: 8px;
#           border: 1px solid rgba(255, 255, 255, 0.3);">
#           {title}
#         </div>
#       </div>
#     </body>
#     </html>
#     """
