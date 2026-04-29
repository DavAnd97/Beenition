import datetime
import itertools
import typing as t

import sqlalchemy as sa
from geoalchemy2 import WKTElement
from geoalchemy2.shape import to_shape

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import POIDBModel
from src.domain import location as domain_location
from src.domain.location import Location
from src.domain.poi import POI, Category, POIId
from src.usecase.protocol.repo.poi import PPOIRepo

if t.TYPE_CHECKING:
    from shapely.geometry import point as shapely_point


class POIRepository(
    base_repository.SQLBaseRepository[
        POI,
        POIDBModel,
    ],
    PPOIRepo,
):
    _model = POIDBModel

    def _map_db_model_to_entity(
        self,
        db_entity: POIDBModel,
        **kwargs: t.Any,
    ) -> POI:
        db_location_shape: shapely_point.Point = to_shape(db_entity.location)  # type: ignore
        location = domain_location.Location(
            latitude=db_location_shape.y, longitude=db_location_shape.x
        )
        category = Category(db_entity.category)
        sub_category = (
            [Category(sub_category) for sub_category in db_entity.sub_category]
            if db_entity.sub_category
            else []
        )

        return POI(
            id=POIId.from_uuid(db_entity.id),
            name=db_entity.name,
            location=location,
            category=category,
            sub_category=sub_category,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: POI) -> dict[str, t.Any]:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return {
            "name": entity.name,
            "location": location,
            "category": entity.category,
            "sub_category": entity.sub_category,
            "version": entity.version,
        }

    def create_mapping(self, entity: POI) -> POIDBModel:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        sub_category = (
            [sub_category.value for sub_category in entity.sub_category]
            if entity.sub_category
            else []
        )
        return self._model(
            id=entity.id.value,
            name=entity.name,
            location=location,
            category=entity.category.value,
            sub_category=sub_category,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )

    def upsert_many(self, entities: t.Iterable[POI]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_pois_query = sa.select(self._model.id).where(
                    self._model.id.in_([poi.id.value for poi in batch])
                )
                existing_poi_ids = {row[0] for row in self.session.execute(existing_pois_query)}

                new_pois = [poi for poi in batch if poi.id.value not in existing_poi_ids]
                updated_pois = [poi for poi in batch if poi.id.value in existing_poi_ids]

            self.update_many(updated_pois)
            self.create_many(new_pois)

    def location_search_radius_meters(
        self, location: Location, radius: float, category: list[Category]
    ) -> t.Iterator[POI]:
        with self.session.begin():
            query = list(
                self.session.query(self._model).filter(
                    sa.and_(
                        sa.func.ST_DWithin(
                            self._model.location,
                            WKTElement(f"POINT({location.longitude} {location.latitude})"),
                            radius,
                            True,
                        ),
                        sa.or_(
                            self._model.category.in_([cat.value for cat in category])
                            if category
                            else sa.true(),
                            *[
                                self._model.sub_category.contains([sub_cat.value])
                                for sub_cat in category
                            ],
                        ),
                    )
                )
            )
            data = [self._map_db_model_to_entity(db_entity=db_entity) for db_entity in query]

        return iter(data)
