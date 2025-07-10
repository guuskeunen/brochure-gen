# render/utils.py
FONT_STACK = "'Didot', 'Baskerville', 'Georgia', serif"  # Didot (first) is primary, the rest are fallbacks


def shared_styles():
    return f"""
    @page {{ size: A4 landscape; margin: 0; }}
    html, body {{ margin: 0; padding: 0; height: 100%; font-family: {FONT_STACK}; }}
    """
