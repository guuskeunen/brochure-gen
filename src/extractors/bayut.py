# src/extractors/bayut.py

import requests
import re
import os
from fastapi import HTTPException
from src.config import BAYUT_BASE_URL, BAYUT_HEADERS
from src.shared_models import PropertyRequest, PropertyDetails, Coordinates, Location
from datetime import datetime


def _first(*vals):
    for v in vals:
        if v not in (None, "", [], {}):
            return v
    return None


def _photo_urls(obj) -> list[str]:
    urls: list[str] = []

    # coverPhoto can be dict with .url / .original_url / .src, or a string
    cp = _first(
        obj.get("coverPhoto"),
        obj.get("cover_photo"),
        obj.get("cover"),
    )
    if isinstance(cp, dict):
        u = _first(cp.get("url"), cp.get("original_url"), cp.get("src"))
        if u:
            urls.append(u)
    elif isinstance(cp, str):
        urls.append(cp)

    # photos can be list of dicts/strings, or nested under media/images
    photos = _first(obj.get("photos"), obj.get("images"), obj.get("media"))
    if isinstance(photos, dict):
        photos = _first(photos.get("photos"), photos.get("images"))

    if isinstance(photos, list):
        for ph in photos:
            if isinstance(ph, dict):
                u = _first(ph.get("url"), ph.get("original_url"), ph.get("src"))
                if u:
                    urls.append(u)
            elif isinstance(ph, str):
                urls.append(ph)

    # de-dupe, keep order
    seen = set()
    dedup = []
    for u in urls:
        if u and u not in seen:
            seen.add(u)
            dedup.append(u)
    return dedup


def _coords(obj) -> Coordinates:
    # Bayut10 commonly returns geography: { lat, lng }
    geo = _first(
        obj.get("geography"),
        obj.get("geolocation"),
        (
            obj.get("location", {}).get("coordinates")
            if isinstance(obj.get("location"), dict)
            else None
        ),
    )
    lat = lng = None
    if isinstance(geo, dict):
        lat = _first(geo.get("lat"), geo.get("latitude"))
        lng = _first(geo.get("lng"), geo.get("lon"), geo.get("longitude"))
    return Coordinates(lat=lat, lng=lng)


def _location(obj) -> Location:
    # Bayut10 usually returns: location: [{name: ...}, {name: ...}, ...]
    loc_list = obj.get("location")
    parts: list[str] = []
    if isinstance(loc_list, list):
        for item in loc_list:
            if isinstance(item, dict):
                name = _first(item.get("name"), item.get("localizedName"))
                if name:
                    parts.append(name)
    elif isinstance(loc_list, dict):
        # older shape fallback
        for key in ["country", "city", "community", "sub_community", "cluster"]:
            v = loc_list.get(key)
            if isinstance(v, dict) and v.get("name"):
                parts.append(v["name"])
            elif isinstance(v, str):
                parts.append(v)

    return Location(
        name=", ".join(parts) if parts else "Unknown",
        coordinates=_coords(obj),
    )


class BayutExtractor:
    def __init__(self):
        self.base_url = BAYUT_BASE_URL.rstrip("/")
        self.headers = BAYUT_HEADERS

    def extract(self, url: str) -> PropertyRequest:
        external_id = self._extract_property_id(url)
        if not external_id:
            # also allow passing a raw numeric id
            if isinstance(url, str) and url.isdigit():
                external_id = url
            else:
                print("🛑 ERROR: Invalid Bayut URL:", url)
                raise HTTPException(status_code=400, detail="Invalid Bayut URL")

        # ✅ Bayut10 uses /details?externalId=...
        full_url = f"{self.base_url}/details"
        params = {"externalId": external_id}

        try:
            resp = requests.get(
                full_url, headers=self.headers, params=params, timeout=10
            )
            resp.raise_for_status()
            payload = resp.json()
        except requests.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                raise HTTPException(status_code=404, detail="Bayut: property not found")
            print("🛑 ERROR in Bayut API request:", e)
            raise HTTPException(status_code=502, detail=f"Bayut API error: {e}")
        except Exception as e:
            print("🛑 ERROR in Bayut API response parsing:", e)
            raise HTTPException(status_code=500, detail="Invalid JSON from Bayut")

        # Some providers wrap with {"result": {...}}
        data = (
            payload.get("result")
            if isinstance(payload, dict) and "result" in payload
            else payload
        )
        if not isinstance(data, dict):
            raise HTTPException(
                status_code=502, detail="Unexpected Bayut response shape"
            )

        # ----- Map fields with fallbacks (Bayut10) -----
        title = _first(data.get("title"), data.get("name"), "Untitled")

        # price -> try AED, or generic value
        price_num = _first(
            data.get("price"), data.get("priceValue"), data.get("priceAED")
        )
        try:
            price = f"AED {int(float(price_num)):,}" if price_num is not None else "N/A"
        except Exception:
            price = "N/A"

        # description (defensive)
        description = (
            _first(
                data.get("description"),
                data.get("description_l1"),
                data.get("desc"),
                "",
            )
            or ""
        ).strip()

        # images
        image_urls = _photo_urls(data)
        hero_image_url = image_urls[0] if image_urls else None

        # amenities often come as list of groups/strings
        amenities: list[str] = []
        raw_amen = _first(data.get("amenities"), data.get("amenities_l1"))
        if isinstance(raw_amen, list):
            for g in raw_amen:
                if isinstance(g, dict):
                    # some shapes: {"amenities": ["Pool", ...]} or {"items": ["Pool"]}
                    items = _first(g.get("items"), g.get("amenities"), g.get("list"))
                    if isinstance(items, list):
                        amenities.extend(
                            [item for item in items if isinstance(item, str)]
                        )
                elif isinstance(g, str):
                    amenities.append(g)

        # details
        rooms = _first(data.get("rooms"), data.get("bedrooms"))
        baths = _first(data.get("baths"), data.get("bathrooms"))
        area = _first(data.get("area"), data.get("size"))
        area_unit = _first(data.get("areaUnit"), data.get("unit"), "sqft")
        area_str = None
        try:
            if area is not None:
                area_str = f"{int(float(area))} {area_unit}".strip()
        except Exception:
            area_str = None

        # completion date / status → "QX YYYY"
        completion_date = "N/A"
        raw_date = _first(
            data.get("completionDate"),
            data.get("handoverDate"),
            data.get("completion_date"),
        )
        if raw_date:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d-%m-%Y"):
                try:
                    dt = datetime.strptime(raw_date, fmt)
                    quarter = (dt.month - 1) // 3 + 1
                    completion_date = f"Q{quarter} {dt.year}"
                    break
                except Exception:
                    pass

        details = PropertyDetails(
            bedrooms=rooms or None,
            bathrooms=baths or None,
            area=area_str,
            completion_date=completion_date,
        )

        location = _location(data)

        # Floor plan (optional; many APIs don’t include this)
        floor_plan_url = None
        fp = _first(data.get("floorPlan"), data.get("floor_plan"))
        if isinstance(fp, dict):
            imgs_2d = _first(fp.get("2d_images"), fp.get("images"), fp.get("urls"))
            if isinstance(imgs_2d, list) and imgs_2d:
                floor_plan_url = imgs_2d[0]

        return PropertyRequest(
            title=title,
            price=price,
            location=location,
            features=amenities or [],
            hero_image_url=hero_image_url,
            description=description,
            distances=None,
            amenities=None,
            image_urls=image_urls or [],
            contact=None,
            details=details,
            floor_plan_url=floor_plan_url,
        )

    def _extract_property_id(self, url: str) -> str:
        # supports .../details-13012886.html ; fallback handled in extract()
        m = re.search(r"details-(\d+)\.html", url)
        return m.group(1) if m else None
