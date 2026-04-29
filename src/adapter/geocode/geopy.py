from functools import lru_cache

import geopy
from geopy import location as geopy_location
from loguru import logger

from src.domain.location import Location
from src.usecase.protocol.geocode import PGeocode


@lru_cache(maxsize=128)
def gecode(address: str) -> geopy_location.Location | None:
    geocders = [
        geopy.ArcGIS(),
        geopy.Nominatim(user_agent="beenition"),
        geopy.Photon(),
    ]

    for geocder in geocders:
        try:
            data = geocder.geocode(address)
            if data:
                return data  # type: ignore
        except Exception as e:
            logger.exception(f"Failed to geocode address: {address}. Because: {e}")
    return None


class Geopy(PGeocode):
    def __init__(self) -> None:
        pass

    def get_location(self, address: str) -> Location | None:
        data = gecode(address)
        if data:
            return Location(
                latitude=data.latitude,
                longitude=data.longitude,
            )
        return None
