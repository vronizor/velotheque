from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

CYCLING_SPORT_TYPES = (
    "Ride",
    "GravelRide",
    "MountainBikeRide",
    "EBikeRide",
    "EMountainBikeRide",
    "VirtualRide",
    "Velomobile",
    "Handcycle",
)
FOOT_SPORT_TYPES = ("Run", "TrailRun", "Walk", "Hike")


def is_foot(sport: str | None) -> bool:
    return sport in FOOT_SPORT_TYPES


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://velotheque:velotheque@localhost:5432/velotheque"

    data_dir: Path = Field(
        Path("/data"), validation_alias=AliasChoices("DATA_DIR", "VELOTHEQUE_DATA_DIR")
    )

    base_url: str = "http://localhost:8000"
    oauth_base_url: str | None = None

    strava_client_id: str = ""
    strava_client_secret: str = ""
    strava_api_base: str = "https://www.strava.com/api/v3"
    strava_oauth_base: str = "https://www.strava.com/oauth"
    strava_scopes: str = "read,activity:read_all,profile:read_all"
    sport_types: tuple[str, ...] = CYCLING_SPORT_TYPES + FOOT_SPORT_TYPES
    sync_overlap_days: int = 14
    rate_limit_margin: int = 3

    map_style_url: str = "https://tiles.openfreemap.org/styles/liberty"
    # Outdoor, Hybrid and Satellite base maps (Satellite = Hybrid's imagery alone): only with a
    # MapTiler key; {key} is filled in.
    maptiler_key: str = ""
    outdoor_style_url: str = "https://api.maptiler.com/maps/outdoor-v4/style.json?key={key}"
    satellite_style_url: str = "https://api.maptiler.com/maps/hybrid-v4/style.json?key={key}"
    # Elevation tiles (TileJSON, terrarium) for the 3D view; empty turns 3D off.
    terrain_url: str = "https://tiles.mapterhorn.com/tilejson.json"
    # Zone for dates typed in forms (component mounts, services); default: the latest ride's.
    timezone: str | None = None

    @property
    def redirect_uri(self) -> str:
        return f"{(self.oauth_base_url or self.base_url).rstrip('/')}/strava/callback"


@lru_cache
def get_settings() -> Settings:
    return Settings()
