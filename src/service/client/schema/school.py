import typing as t
import uuid

import pydantic

from src.domain.location import Address, Building
from src.domain.school import School, SchoolRating


class SearchByLocation(pydantic.BaseModel):
    latitude: float
    longitude: float
    radius: float = pydantic.Field(default=100, description="Radius in meters")


class SearchByOnTheMarketId(pydantic.BaseModel):
    id: uuid.UUID
    radius: float = pydantic.Field(default=100, description="Radius in meters")


class SearchBySchoolId(pydantic.BaseModel):
    school_id: uuid.UUID


class OffstedRatingPdfResponse(pydantic.BaseModel):
    url: str


class SchoolSchemaResponse(pydantic.BaseModel):
    latest_rating: SchoolRating | None
    school: School
    latitude: float | None = pydantic.Field(default=None)
    longitude: float | None = pydantic.Field(default=None)
    address: Address | None = pydantic.Field(default=None)

    @classmethod
    def from_domain(
        cls, school: School, building: Building, latest_rating: SchoolRating | None
    ) -> t.Self:
        latitude = building.location.latitude if building.location else None
        longitude = building.location.longitude if building.location else None
        address = building.address if building.address else None
        return cls(
            latest_rating=latest_rating,
            school=school,
            latitude=latitude,
            longitude=longitude,
            address=address,
        )
