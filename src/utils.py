def is_dark(hex_color):
    """Returns True if the hex color is 'dark' based on perceived brightness"""
    hex_color = hex_color.lstrip("#")
    r, g, b = [int(hex_color[i : i + 2], 16) for i in (0, 2, 4)]
    brightness = (r * 299 + g * 587 + b * 114) / 1000
    return brightness > 150  # Lower threshold to treat saturated blues as dark
