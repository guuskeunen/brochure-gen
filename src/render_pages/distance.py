from .jinja_env import jinja_env
from ..utils import FONT_STACK


def render_distance_page(distances, background_image_url):
    template = jinja_env.get_template("distance_page.html.j2")
    return template.render(
        distances=distances,
        background_image_url=background_image_url,
        font_stack=FONT_STACK,
    )


# def render_distance_page(distances: List[dict], background_image_url: str = "") -> str:
#     distance_items = "".join(
#         f"<div class='row'><span class='label'>{item['name']}</span><span class='value'>{item['distance']}</span></div>"
#         for item in distances
#     )

#     return f"""
#     <html>
#     <head>
#       <style>
#         @page {{ size: A4 landscape; margin: 0; }}
#         html, body {{
#           margin: 0;
#           padding: 0;
#           height: 100%;
#           font-family: {FONT_STACK};
#         }}
#         .container {{
#           display: flex;
#           width: 100%;
#           height: 100%;
#         }}
#         .image {{
#           flex: 3;
#           background: url('{background_image_url}') center/cover no-repeat;
#         }}
#         .info {{
#           flex: 1;
#           background: white;
#           padding: 2rem;
#           display: flex;
#           flex-direction: column;
#           overflow-y: auto;
#         }}
#         h2 {{
#           font-size: 36pt;
#           margin-bottom: 1.5rem;
#           color: #111;
#         }}
#         .row {{
#           display: flex;
#           justify-content: space-between;
#           align-items: center;      /* vertically center items */
#           font-size: 18pt;
#           padding: 0.5rem 0;
#           border-bottom: 1px solid #ccc;
#         }}
#         .row:last-child {{
#           flex-shrink: 0;
#           white-space: nowrap;
#           margin-left: 1rem;       /* a little gap from the name */
#           border-bottom: none; }}
#         .label, .value {{
#           width: 48%;
#           word-wrap: break-word;
#         }}
#       </style>
#     </head>
#     <body>
#       <div class="container">
#         <div class="image"></div>
#         <div class="info">
#           <h2>Distances</h2>
#           {distance_items}
#         </div>
#       </div>
#     </body>
#     </html>
#     """
