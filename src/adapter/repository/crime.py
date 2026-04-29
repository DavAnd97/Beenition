import datetime
import itertools
import typing as t

import sqlalchemy as sa
from geoalchemy2 import WKTElement
from geoalchemy2.shape import to_shape

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import crime as db_model_crime
from src.domain import crime as domain_crime
from src.domain import location as domain_location
from src.domain.crime import Crime
from src.domain.location import Location
from src.usecase.protocol.repo.crime import PCrimeRepo

if t.TYPE_CHECKING:
    from shapely.geometry import point as shapely_point


class CrimeRepository(
    base_repository.SQLBatchCRUDRepository[
        domain_crime.Crime,
        db_model_crime.CrimeDBModel,
    ],
    PCrimeRepo,
):
    _model = db_model_crime.CrimeDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_crime.CrimeDBModel,
        **kwargs: t.Any,
    ) -> domain_crime.Crime:
        db_location_shape: shapely_point.Point = to_shape(db_entity.location)  # type: ignore
        location = domain_location.Location(
            latitude=db_location_shape.y, longitude=db_location_shape.x
        )

        return domain_crime.Crime(
            id=domain_crime.CrimeId.from_uuid(db_entity.id),
            location=location,
            crime_type=domain_crime.CrimeType(db_entity.crime_type),
            registration_number=db_entity.registration_number,
            reported_at=db_entity.reported_at,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_crime.Crime) -> dict[str, t.Any]:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return {
            "location": location,
            "registration_number": entity.registration_number,
            "crime_type": entity.crime_type.value,
            "reported_at": entity.reported_at,
            "updated_at": entity.updated_at,
            "version": entity.version,
        }

    def create_mapping(self, entity: domain_crime.Crime) -> db_model_crime.CrimeDBModel:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return self._model(
            id=entity.id.value,
            location=location,
            crime_type=entity.crime_type.value,
            registration_number=entity.registration_number,
            reported_at=entity.reported_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )

    def upsert_many(self, entities: t.Iterable[domain_crime.Crime]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_crime_ids = sa.select(self._model.id).where(
                    sa.or_(
                        self._model.id.in_([entity.id.value for entity in batch]),
                        self._model.registration_number.in_(
                            [entity.registration_number for entity in batch]
                        ),
                    )
                )
                existing_crime_ids = {row[0] for row in self.session.execute(existing_crime_ids)}

                existing_crime = [
                    entity for entity in batch if entity.id.value in existing_crime_ids
                ]
                new_crime = [
                    entity for entity in batch if entity.id.value not in existing_crime_ids
                ]

            # Update existing buildings
            self.update_many(existing_crime, allow_none=False)
            # Create new buildings
            self.create_many(new_crime)

    def location_search_radius_meters(
        self, location: Location, radius: float, since: datetime.datetime
    ) -> t.Iterator[Crime]:
        with self.session.begin():
            query = list(
                self.session.query(self._model).filter(
                    sa.and_(
                        self._model.location.ST_DWithin(
                            WKTElement(f"POINT({location.longitude} {location.latitude})"),
                            radius,
                            True,
                        ),
                        self._model.reported_at >= since,
                    )
                )
            )
            data = [self._map_db_model_to_entity(db_entity=db_entity) for db_entity in query]

        return iter(data)
