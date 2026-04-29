import datetime
import typing as t
import uuid

import pydantic

from src.domain.crime import Crime, CrimeType
from src.domain.location import Location


class SearchByLocation(pydantic.BaseModel):
    latitude: float
    longitude: float
    radius: float = pydantic.Field(default=100, description="Radius in meters")
    since: datetime.datetime = pydantic.Field(
        default_factory=lambda: datetime.datetime.now(tz=datetime.UTC)
        - datetime.timedelta(days=30),
        description="Since when to search",
    )


class SearchByOnTheMarketId(pydantic.BaseModel):
    id: uuid.UUID
    radius: float = pydantic.Field(default=100, description="Radius in meters")
    since: datetime.datetime = pydantic.Field(
        default_factory=lambda: datetime.datetime.now(tz=datetime.UTC)
        - datetime.timedelta(days=30),
        description="Since when to search",
    )


class CrimeSchemaResponse(pydantic.BaseModel):
    location: Location
    crime_type: CrimeType
    reported_at: datetime.datetime

    @classmethod
    def from_domain(cls, crime: Crime) -> t.Self:
        return cls(
            location=crime.location, crime_type=crime.crime_type, reported_at=crime.reported_at
        )
