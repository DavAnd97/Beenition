import enum
import typing as t
import uuid

import pydantic
import shapely

from src.domain import base_entity
from src.domain.exception import InvalidPolygonError, LocationError

MAX_LATITUDE = 90
MAX_LONGITUDE = 180
MIN_NUMBER_OF_POINTS_POLYGON = 4


class Country(enum.StrEnum):
    GB = enum.auto()


class Location(pydantic.BaseModel):
    """Latitude and longitude of a location."""

    latitude: float
    longitude: float

    @pydantic.field_validator("latitude")
    @classmethod
    def validate_latitude(cls, value: float) -> float:
        """Validate the latitude by checking if it is between -90 and 90."""
        if abs(value) > MAX_LATITUDE:
            raise LocationError("Latitude must be between -90 and 90")
        return value

    @pydantic.field_validator("longitude")
    @classmethod
    def validate_longitude(cls, value: float) -> float:
        """Validate the longitude by checking if it is between -180 and 180."""
        if abs(value) > MAX_LONGITUDE:
            raise LocationError("Longitude must be between -180 and 180")
        return value

    def __str__(self) -> str:
        """Return the location as a string."""
        return f"{self.latitude}, {self.longitude}"


class Polygon(pydantic.BaseModel):
    """
    A polygon defined by a list of locations. A polygon must be closed and have at least 4 points.
    It is also impossible for a polygon to have self-intersections.

    """

    locations: list[Location]

    @pydantic.field_validator("locations")
    @classmethod
    def validate_locations(cls, value: list[Location]) -> list[Location]:
        """
        Validate the polygon.

        - A polygon must be closed and have at least 4 points.
        - It is also impossible for a polygon to have self-intersections.
        """
        if value[0] != value[-1]:
            raise InvalidPolygonError("Polygon must be closed")

        if len(value) < MIN_NUMBER_OF_POINTS_POLYGON:
            raise InvalidPolygonError("Polygon must have at least 4 points")

        shapely_polygon = shapely.geometry.Polygon([(loc.latitude, loc.longitude) for loc in value])
        if not shapely_polygon.is_valid:
            raise InvalidPolygonError("Invalid polygon")

        return value


class Address(pydantic.BaseModel):
    """Address of a location."""

    house_number: str | None = pydantic.Field(description="House number e.g. 10", default=None)
    street: str | None = pydantic.Field(description="Street name e.g. Downing Street", default=None)
    county: str | None = pydantic.Field(
        default=None, description="County of the address e.g. Greater London"
    )
    locality: str | None = pydantic.Field(
        default=None, description="Locality of the address e.g. Westminster"
    )
    town_city: str | None = pydantic.Field(
        default=None, description="Town or city of the address e.g. London"
    )
    district: str | None = pydantic.Field(
        default=None, description="District of the address e.g. Westminster"
    )
    postcode: str | None = pydantic.Field(description="Postal code e.g. SW1A 1AA", default=None)
    country: Country = pydantic.Field(description="Country of the address e.g. GB")

    def to_searchable_string(self) -> str:
        """Convert the address to a searchable string."""
        return " ".join(
            [
                self.house_number or "",
                self.street or "",
                self.county or "",
                self.locality or "",
                self.town_city or "",
                self.district or "",
                self.postcode or "",
                self.country,
            ]
        )


class PostcodeLookupId(base_entity.BaseEntityId):
    """Unique identifier of the house transaction."""

    entity_id_prefix = "post_code_lookup"


class PostcodeLookup(base_entity.BaseEntity[PostcodeLookupId]):
    """Postcode matches a location."""

    postcode: str = pydantic.Field(description="Postcode e.g. SW1A 1AA")
    location: Location = pydantic.Field(description="Location of the postcode.")
    country: Country = pydantic.Field(description="Country of the address e.g. GB")


class BuildingId(base_entity.BaseEntityId):
    """Unique identifier of the building."""

    entity_id_prefix = "building"

    @classmethod
    def new(cls) -> t.Self:
        raise NotImplementedError(
            "BuildingId.new() is not implemented for building."
            " Use instead BuildingId.build(registration_number: str) to create a new BuildingId"
        )

    @classmethod
    def build(cls, registration_number: str) -> t.Self:
        return cls(
            value=uuid.uuid5(uuid.NAMESPACE_DNS, registration_number), prefix=cls.entity_id_prefix
        )


class Building(base_entity.BaseEntity[BuildingId]):
    """A building base."""

    address: Address | None = pydantic.Field(description="Address of the building.", default=None)
    location: Location | None = pydantic.Field(
        description="Location of the building.", default=None
    )
    polygons: list[Polygon] | None = pydantic.Field(
        default=None, description="Polygon(s) of the building."
    )
    registration_number: str = pydantic.Field(
        description="Registration number of the building unique to each country."
    )

    @pydantic.model_validator(mode="before")
    @classmethod
    def disallow_empty(cls, values: dict[str, t.Any]) -> dict[str, t.Any]:
        """Ensure that either address or location is provided."""
        if not values.get("address") and not values.get("location"):
            raise ValueError("Either address or location must be provided")
        return values
