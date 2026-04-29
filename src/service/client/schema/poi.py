import typing as t

import pydantic

from src.domain.location import Location
from src.domain.poi import POI, Category


class SearchByLocation(pydantic.BaseModel):
    latitude: float
    longitude: float
    radius: float = pydantic.Field(default=100, description="Radius in meters")
    category: list[Category] = pydantic.Field()


class POIResponse(pydantic.BaseModel):
    name: str
    location: Location
    category: Category
    sub_category: list[Category]

    @classmethod
    def from_domain(cls, poi: POI) -> t.Self:
        return cls(
            name=poi.name,
            location=poi.location,
            category=poi.category,
            sub_category=poi.sub_category,
        )
