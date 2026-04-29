# pyright: reportIncompatibleVariableOverride=false
import random

import factory
from factory import fuzzy

from src.domain import location as location_domain


class LocationFactory(factory.Factory[location_domain.Location]):
    class Meta:
        model = location_domain.Location

    latitude = factory.Faker("latitude")
    longitude = factory.Faker("longitude")


class PolygonFactory(factory.Factory[location_domain.Polygon]):
    class Meta:
        model = location_domain.Polygon

    @staticmethod
    def _generate_locations() -> list[location_domain.Location]:
        return [
            location_domain.Location(latitude=0, longitude=0),
            location_domain.Location(latitude=0, longitude=1),
            location_domain.Location(latitude=2, longitude=1),
            location_domain.Location(latitude=3, longitude=0),
            location_domain.Location(latitude=0, longitude=0),
        ]

    locations = factory.LazyAttribute(lambda _: PolygonFactory._generate_locations())  # type: ignore


class AddressFactory(factory.Factory[location_domain.Address]):
    class Meta:
        model = location_domain.Address

    house_number = factory.Faker("building_number")
    street = factory.Faker("street_name")
    county = factory.Faker("city")
    town_city = factory.Faker("city")
    district = factory.Faker("city")
    locality = factory.Faker("city")
    postcode = factory.Faker("postcode")
    country = fuzzy.FuzzyChoice(location_domain.Country)


class PostcodeLookupFactory(factory.Factory[location_domain.PostcodeLookup]):
    class Meta:
        model = location_domain.PostcodeLookup

    id = factory.LazyFunction(location_domain.PostcodeLookupId.new)
    postcode = factory.Faker("postcode")
    location = LocationFactory()
    country = fuzzy.FuzzyChoice(location_domain.Country)


class BuildingIdFactory(factory.Factory[location_domain.BuildingId]):
    class Meta:
        model = location_domain.BuildingId

    entity_id_prefix = "building"
    value = factory.Faker("uuid4")
    prefix = "building"


class BuildingFactory(factory.Factory[location_domain.Building]):
    class Meta:
        model = location_domain.Building

    id = factory.SubFactory(BuildingIdFactory)
    address = factory.SubFactory(AddressFactory)
    registration_number = factory.Faker("building_number")
    location = factory.SubFactory(LocationFactory)
    polygons = factory.LazyAttribute(
        lambda _: [PolygonFactory() for _ in range(random.randint(1, 5))]  # noqa: S311
    )
