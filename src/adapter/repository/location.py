import datetime
import itertools
import typing as t

import sqlalchemy as sa
from geoalchemy2 import WKBElement, WKTElement
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry.multipolygon import MultiPolygon
from shapely.geometry.polygon import Polygon

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import location as db_model_location
from src.domain import location as domain_location
from src.domain.location import Address, Country, Location

if t.TYPE_CHECKING:
    from shapely.geometry import point as shapely_point


class PostcodeLookupRepository(
    base_repository.SQLBaseRepository[
        domain_location.PostcodeLookup,
        db_model_location.PostcodeLookupDBModel,
    ]
):
    _model = db_model_location.PostcodeLookupDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_location.PostcodeLookupDBModel,
        **kwargs: t.Any,
    ) -> domain_location.PostcodeLookup:
        db_location_shape: shapely_point.Point = to_shape(db_entity.location)  # type: ignore
        location = domain_location.Location(
            latitude=db_location_shape.y, longitude=db_location_shape.x
        )

        return domain_location.PostcodeLookup(
            id=domain_location.PostcodeLookupId.from_uuid(db_entity.id),
            postcode=db_entity.postcode,
            location=location,
            country=db_entity.country,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_location.PostcodeLookup) -> dict[str, t.Any]:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return {
            "postcode": entity.postcode,
            "location": location,
            "country": entity.country,
            "version": entity.version,
        }

    def create_mapping(
        self, entity: domain_location.PostcodeLookup
    ) -> db_model_location.PostcodeLookupDBModel:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return self._model(
            id=entity.id.value,
            postcode=entity.postcode,
            location=location,
            country=entity.country,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )


class BuildingRepository(
    base_repository.SQLBatchCRUDRepository[
        domain_location.Building,
        db_model_location.BuildingDBModel,
    ]
):
    _model = db_model_location.BuildingDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_location.BuildingDBModel,
        **kwargs: t.Any,
    ) -> domain_location.Building:
        if db_entity.location:
            db_location = to_shape(db_entity.location)
            location = domain_location.Location(
                latitude=db_location.y,  # type: ignore
                longitude=db_location.x,  # type: ignore
            )
        else:
            location = None

        if db_entity.polygons:
            db_polygons: MultiPolygon = to_shape(db_entity.polygons)  # type: ignore
            polygons = [
                domain_location.Polygon(
                    locations=[
                        domain_location.Location(latitude=y, longitude=x)
                        for x, y in polygon.exterior.coords
                    ]
                )
                for polygon in db_polygons.geoms
            ]

        else:
            polygons = None

        if db_entity.country:
            address = Address(
                house_number=db_entity.house_number,
                street=db_entity.street,
                county=db_entity.county,
                locality=db_entity.locality,
                town_city=db_entity.town_city,
                district=db_entity.district,
                postcode=db_entity.postcode,
                country=Country(db_entity.country),
            )
        else:
            address = None

        return domain_location.Building(
            id=domain_location.BuildingId.from_uuid(db_entity.id),
            address=address,
            location=location,
            polygons=polygons,
            registration_number=db_entity.registration_number,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def _location_to_wkt(self, location: Location | None) -> WKTElement | None:
        if location is None:
            return None
        return WKTElement(f"POINT({location.longitude} {location.latitude})")

    def _polygons_to_wkt(
        self, entity_polygons: list[domain_location.Polygon] | None
    ) -> WKBElement | None:
        # Create a list of Polygons from entity polygons
        if entity_polygons is None:
            return None
        polygons = [
            Polygon([(point.longitude, point.latitude) for point in polygon.locations])
            for polygon in entity_polygons
        ]

        # Construct the MultiPolygon from the list of Polygons
        return from_shape(MultiPolygon(polygons))

    def update_mapping(self, entity: domain_location.Building) -> dict[str, t.Any]:
        if entity.address:
            address_values = {
                "house_number": entity.address.house_number,
                "street": entity.address.street,
                "county": entity.address.county,
                "locality": entity.address.locality,
                "town_city": entity.address.town_city,
                "district": entity.address.district,
                "postcode": entity.address.postcode,
                "country": entity.address.country,
            }
        else:
            address_values = {
                "house_number": None,
                "street": None,
                "county": None,
                "locality": None,
                "town_city": None,
                "district": None,
                "postcode": None,
                "country": None,
            }

        return {
            "polygons": self._polygons_to_wkt(entity.polygons),
            "location": self._location_to_wkt(entity.location),
            "version": entity.version,
            **address_values,
        }

    def create_mapping(self, entity: domain_location.Building) -> db_model_location.BuildingDBModel:
        address_values = {}

        if entity.address:
            address_values = {
                "house_number": entity.address.house_number,
                "street": entity.address.street,
                "county": entity.address.county,
                "locality": entity.address.locality,
                "town_city": entity.address.town_city,
                "district": entity.address.district,
                "postcode": entity.address.postcode,
                "country": entity.address.country,
            }

        return self._model(
            id=entity.id.value,
            location=self._location_to_wkt(entity.location),
            polygons=self._polygons_to_wkt(entity.polygons),
            registration_number=entity.registration_number,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
            **address_values,
        )

    def upsert_many(self, entities: t.Iterable[domain_location.Building]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_building_ids = sa.select(self._model.id).where(
                    self._model.id.in_([entity.id.value for entity in batch]),
                )
                existing_building_ids = {
                    row[0] for row in self.session.execute(existing_building_ids)
                }

                existing_buildings = [
                    entity for entity in batch if entity.id.value in existing_building_ids
                ]
                new_buildings = [
                    entity for entity in batch if entity.id.value not in existing_building_ids
                ]

            # Update existing buildings
            self.update_many(existing_buildings, allow_none=False)
            # Create new buildings
            self.create_many(new_buildings)
