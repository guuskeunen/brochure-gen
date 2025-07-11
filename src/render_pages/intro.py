from ..utils import FONT_STACK
from .jinja_env import jinja_env


def render_intro_page(title, features, hero_image_url, brochure_text):
    template = jinja_env.get_template("intro_page.html.j2")
    return template.render(
        title=title,
        features=features,
        hero_image_url=hero_image_url,
        brochure_text=brochure_text,
        font_stack=FONT_STACK,
    )


# def render_intro_page(title, features, hero_image_url, brochure_text):
#     return f"""
#     <html>
#     <head>
#       <style>
#         @page {{ size: A4 landscape; margin: 0; }}
#         html, body {{ margin: 0; padding: 0; height: 100%; }}
#         body {{ font-family: {FONT_STACK}; background: black; }}
#         .cover {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
#         .hero {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
#         .overlay {{ position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to bottom, rgba(0,0,0,0.5), rgba(0,0,0,0.3)); display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; padding: 2rem; color: #f5f5f5; }}
#         h1 {{ font-size: 48pt; font-weight: 300; margin-bottom: 1.5rem; text-shadow: 2px 2px 6px rgba(0,0,0,0.7); }}
#         p {{ font-size: 18pt; max-width: 80%; line-height: 1.6; text-shadow: 1px 1px 4px rgba(0,0,0,0.6); }}
#       </style>
#     </head>
#     <body>
#       <div class="cover">
#         {'<img class="hero" src="' + hero_image_url + '" />' if hero_image_url else ''}
#         <div class="overlay">
#           <h1>{title}</h1>
#           <p>{brochure_text}</p>
#         </div>
#       </div>
#     </body>
#     </html>
#     """
