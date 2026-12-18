import hashlib
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from fastapi.templating import Jinja2Templates
from sqlalchemy import Connection

from velotheque.config import get_settings, is_foot
from velotheque.db import get_engine

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
STATIC_DIR = Path(__file__).parent / "static"
# Appended to asset URLs so browsers fetch the new CSS/JS after a deploy.
templates.env.globals["static_version"] = hashlib.sha256(
    b"".join(p.read_bytes() for p in sorted(STATIC_DIR.glob("*.*")))
).hexdigest()[:10]


def get_conn() -> Iterator[Connection]:
    with get_engine().connect() as conn:
        yield conn


def km(meters) -> str:
    return f"{(meters or 0) / 1000:,.1f}".replace(",", " ")


def whole(value) -> str:
    return f"{round(value or 0):,}".replace(",", " ")


def duration(seconds) -> str:
    minutes = round((seconds or 0) / 60)
    return f"{minutes // 60}:{minutes % 60:02d}"


def hours(seconds) -> str:
    return f"{(seconds or 0) / 3600:,.0f}".replace(",", " ")


def percent(fraction) -> str:
    if fraction is None:
        return "–"
    value = fraction * 100
    return f"{value:.0f}%" if value >= 1 or value == 0 else "<1%"


def pace(meters, seconds) -> str:
    if not meters or not seconds:
        return "–"
    per_km = round(seconds / (meters / 1000))
    return f"{per_km // 60}:{per_km % 60:02d}"


def when(value: datetime | None, fmt: str = "%Y-%m-%d %H:%M") -> str:
    return value.strftime(fmt) if value else ""


def local(value: datetime | None, zone, fmt: str = "%Y-%m-%d %H:%M") -> str:
    return value.astimezone(zone).strftime(fmt) if value else ""


def ago(delta) -> str:
    if delta is None:
        return ""
    minutes = int(delta.total_seconds() // 60)
    if minutes < 60:
        return f"{minutes} min"
    if minutes < 48 * 60:
        return f"{minutes // 60} h"
    return f"{minutes // (24 * 60)} d"


templates.env.filters.update(
    percent=percent,
    km=km,
    whole=whole,
    duration=duration,
    hours=hours,
    when=when,
    local=local,
    ago=ago,
    pace=pace,
)
templates.env.tests["foot"] = is_foot


def map_config() -> dict:
    """Base maps and the 3D elevation source, for the map pages' JavaScript."""
    settings = get_settings()
    bases = [{"id": "map", "name": "Map", "url": settings.map_style_url}]
    if settings.maptiler_key:
        outdoor = settings.outdoor_style_url.replace("{key}", settings.maptiler_key)
        bases.append({"id": "outdoor", "name": "Outdoor", "url": outdoor})
        url = settings.satellite_style_url.replace("{key}", settings.maptiler_key)
        bases.append({"id": "hybrid", "name": "Hybrid", "url": url})
        bases.append({"id": "satellite", "name": "Satellite", "url": url, "raster_only": True})
    return {"bases": bases, "terrain": settings.terrain_url or None}


templates.env.globals["map_config"] = map_config
