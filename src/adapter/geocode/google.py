from functools import lru_cache

import googlemaps
from loguru import logger
from pydantic import BaseModel, Field

from src.common.config import config
from src.domain.location import Location
from src.usecase.protocol.geocode import PGeocode


class AddressComponent(BaseModel):
    long_name: str | None = Field(None, alias="long_name")
    short_name: str | None = Field(None, alias="short_name")
    types: list[str] | None = Field(None, alias="types")


class GLocation(BaseModel):
    lat: float | None = Field(None, alias="lat")
    lng: float | None = Field(None, alias="lng")


class Viewport(BaseModel):
    northeast: GLocation | None = Field(None, alias="northeast")
    southwest: GLocation | None = Field(None, alias="southwest")


class Geometry(BaseModel):
    location: GLocation | None = Field(None, alias="location")
    location_type: str | None = Field(None, alias="location_type")
    viewport: Viewport | None = Field(None, alias="viewport")


class PlusCode(BaseModel):
    compound_code: str | None = Field(None, alias="compound_code")
    global_code: str | None = Field(None, alias="global_code")


class Result(BaseModel):
    address_components: list[AddressComponent] | None = Field(None, alias="address_components")
    formatted_address: str | None = Field(None, alias="formatted_address")
    geometry: Geometry | None = Field(None, alias="geometry")
    place_id: str | None = Field(None, alias="place_id")
    plus_code: PlusCode | None = Field(None, alias="plus_code")
    types: list[str] | None = Field(None, alias="types")


class GoogleMapsResponse(BaseModel):
    results: list[Result]


@lru_cache(maxsize=128)
def gecode(address: str) -> GoogleMapsResponse | None:
    logger.debug(f"Geocoding address: {address}")

    # Generate an access token
    gmaps: googlemaps.Client = googlemaps.Client(key=config.GCP_GEOCODE_CONFIG.API_KEY)  # type: ignore
    data = gmaps.geocode(address)  # type: ignore
    if data:
        return GoogleMapsResponse.model_validate({"results": data})
    return None


class GoogleGeocode(PGeocode):
    def __init__(self) -> None:
        pass

    def get_location(self, address: str) -> Location | None:
        data: GoogleMapsResponse | None = gecode(address)
        if data:
            try:
                return Location(
                    latitude=data.results[0].geometry.location.lat,  # type: ignore
                    longitude=data.results[0].geometry.location.lng,  # type: ignore
                )
            except (KeyError, IndexError) as e:
                logger.error(f"Failed to get location from google maps: {e}")
        return None
