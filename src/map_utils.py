import requests


def get_google_maps_link(lat, lng):
    """Returns a safe public Google Maps search link."""
    return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"


def get_static_map_image(lat, lng, api_key, size="640x400", zoom=15):
    base_url = "https://maps.googleapis.com/maps/api/staticmap"
    # Add marker with lat/lng
    marker = f"color:red|{lat},{lng}"
    url = (
        f"{base_url}?center={lat},{lng}&zoom={zoom}&size={size}"
        f"&markers={marker}&key={api_key}"
    )
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch map: {response.status_code}, {response.text}")
    return response.content
