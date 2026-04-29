import datetime
import itertools
import typing as t

import sqlalchemy as sa
from geoalchemy2 import WKTElement

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import BuildingDBModel
from src.adapter.repository.db_model import school as db_model_school
from src.domain import school as domain_school
from src.domain.location import BuildingId, Location
from src.usecase.protocol.repo.entity import PBatchCRUDRepository
from src.usecase.protocol.repo.school import PSchoolRepo


class SchoolRepository(
    base_repository.SQLBaseRepository[
        domain_school.School,
        db_model_school.SchoolDBModel,
    ],
    PSchoolRepo,
):
    _model = db_model_school.SchoolDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_school.SchoolDBModel,
        **kwargs: t.Any,
    ) -> domain_school.School:
        return domain_school.School(
            id=domain_school.SchoolId.from_uuid(db_entity.id),
            building_id=BuildingId.from_uuid(db_entity.building_id),
            name=db_entity.name,
            school_type_group=domain_school.SchoolTypeGroup(db_entity.school_type_group)
            if db_entity.school_type_group
            else None,
            registration_number=db_entity.registration_number,
            school_open=domain_school.SchoolOpen(db_entity.school_open)
            if db_entity.school_open
            else None,
            open_date=db_entity.open_date,
            close_date=db_entity.close_date,
            school_type=domain_school.SchoolType(db_entity.school_type)
            if db_entity.school_type
            else None,
            min_age=db_entity.min_age,
            max_age=db_entity.max_age,
            boarding=domain_school.Boarding(db_entity.boarding) if db_entity.boarding else None,
            has_nursery=db_entity.has_nursery,
            has_sixth_form=db_entity.has_sixth_form,
            gender=domain_school.Gender(db_entity.gender) if db_entity.gender else None,
            religious_ethos=domain_school.ReligiousEthos(db_entity.religious_ethos)
            if db_entity.religious_ethos
            else None,
            religious_character=domain_school.ReligiousCharacter(db_entity.religious_character)
            if db_entity.religious_character
            else None,
            has_special_classes=db_entity.has_special_classes,
            school_capacity=db_entity.school_capacity,
            number_of_pupils=db_entity.number_of_pupils,
            number_of_boys=db_entity.number_of_boys,
            number_of_girls=db_entity.number_of_girls,
            school_website=db_entity.school_website,
            telephone=db_entity.telephone,
            sen1=domain_school.SEN1(db_entity.sen1) if db_entity.sen1 else None,
            sen2=domain_school.SEN2(db_entity.sen2) if db_entity.sen2 else None,
            sen3=domain_school.SEN3(db_entity.sen3) if db_entity.sen3 else None,
            sen4=domain_school.SEN4(db_entity.sen4) if db_entity.sen4 else None,
            sen5=domain_school.SEN5(db_entity.sen5) if db_entity.sen5 else None,
            sen6=domain_school.SEN6(db_entity.sen6) if db_entity.sen6 else None,
            sen7=domain_school.SEN7(db_entity.sen7) if db_entity.sen7 else None,
            sen8=domain_school.SEN8(db_entity.sen8) if db_entity.sen8 else None,
            sen9=domain_school.SEN9(db_entity.sen9) if db_entity.sen9 else None,
            sen10=domain_school.SEN10(db_entity.sen10) if db_entity.sen10 else None,
            sen11=domain_school.SEN11(db_entity.sen11) if db_entity.sen11 else None,
            sen12=domain_school.SEN12(db_entity.sen12) if db_entity.sen12 else None,
            sen13=domain_school.SEN13(db_entity.sen13) if db_entity.sen13 else None,
            school_rating_type=domain_school.SchoolRatingAgencyType(db_entity.school_rating_type)
            if db_entity.school_rating_type
            else None,
            next_inspection_date=db_entity.next_inspection_date,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_school.School) -> dict[str, t.Any]:
        entity = entity.update_version()
        return {
            "building_id": entity.building_id.value,
            "name": entity.name,
            "school_type_group": entity.school_type_group,
            "registration_number": entity.registration_number,
            "school_open": entity.school_open,
            "open_date": entity.open_date,
            "close_date": entity.close_date,
            "school_type": entity.school_type,
            "min_age": entity.min_age,
            "max_age": entity.max_age,
            "boarding": entity.boarding,
            "has_nursery": entity.has_nursery,
            "has_sixth_form": entity.has_sixth_form,
            "gender": entity.gender,
            "religious_ethos": entity.religious_ethos,
            "religious_character": entity.religious_character,
            "has_special_classes": entity.has_special_classes,
            "school_capacity": entity.school_capacity,
            "number_of_pupils": entity.number_of_pupils,
            "number_of_boys": entity.number_of_boys,
            "number_of_girls": entity.number_of_girls,
            "school_website": entity.school_website,
            "telephone": entity.telephone,
            "sen1": entity.sen1,
            "sen2": entity.sen2,
            "sen3": entity.sen3,
            "sen4": entity.sen4,
            "sen5": entity.sen5,
            "sen6": entity.sen6,
            "sen7": entity.sen7,
            "sen8": entity.sen8,
            "sen9": entity.sen9,
            "sen10": entity.sen10,
            "sen11": entity.sen11,
            "sen12": entity.sen12,
            "sen13": entity.sen13,
            "school_rating_type": entity.school_rating_type,
            "next_inspection_date": entity.next_inspection_date,
            "version": entity.version,
        }

    def create_mapping(self, entity: domain_school.School) -> db_model_school.SchoolDBModel:
        return self._model(
            id=entity.id.value,
            building_id=entity.building_id.value,
            name=entity.name,
            school_type_group=entity.school_type_group,
            registration_number=entity.registration_number,
            school_open=entity.school_open,
            open_date=entity.open_date,
            close_date=entity.close_date,
            school_type=entity.school_type,
            min_age=entity.min_age,
            max_age=entity.max_age,
            boarding=entity.boarding,
            has_nursery=entity.has_nursery,
            has_sixth_form=entity.has_sixth_form,
            gender=entity.gender,
            religious_ethos=entity.religious_ethos,
            religious_character=entity.religious_character,
            has_special_classes=entity.has_special_classes,
            school_capacity=entity.school_capacity,
            number_of_pupils=entity.number_of_pupils,
            number_of_boys=entity.number_of_boys,
            number_of_girls=entity.number_of_girls,
            school_website=entity.school_website,
            telephone=entity.telephone,
            sen1=entity.sen1,
            sen2=entity.sen2,
            sen3=entity.sen3,
            sen4=entity.sen4,
            sen5=entity.sen5,
            sen6=entity.sen6,
            sen7=entity.sen7,
            sen8=entity.sen8,
            sen9=entity.sen9,
            sen10=entity.sen10,
            sen11=entity.sen11,
            sen12=entity.sen12,
            sen13=entity.sen13,
            school_rating_type=entity.school_rating_type,
            next_inspection_date=entity.next_inspection_date,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )

    def upsert_many(self, entities: t.Iterable[domain_school.School]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_school_ratings_ids = sa.select(self._model.id).where(
                    sa.or_(
                        self._model.id.in_([entity.id.value for entity in batch]),
                        self._model.registration_number.in_(
                            [entity.registration_number for entity in batch]
                        ),
                    )
                )
                existing_school_ratings_ids = {
                    row[0] for row in self.session.execute(existing_school_ratings_ids)
                }

                existing_school_ratings = [
                    entity for entity in batch if entity.id.value in existing_school_ratings_ids
                ]
                new_school_ratings = [
                    entity for entity in batch if entity.id.value not in existing_school_ratings_ids
                ]

            # Update existing buildings
            self.update_many(existing_school_ratings, allow_none=False)
            # Create new buildings
            self.create_many(new_school_ratings)

    def location_search_radius_meters(
        self, location: Location, radius: float
    ) -> t.Iterator[domain_school.School]:
        with self.session.begin():
            query = list(
                self.session.query(self._model)
                .join(
                    BuildingDBModel,
                )
                .filter(
                    sa.func.ST_DWithin(
                        BuildingDBModel.location,
                        WKTElement(f"POINT({location.longitude} {location.latitude})"),
                        radius,
                        True,
                    )
                )
            )
            data = [self._map_db_model_to_entity(db_entity=db_entity) for db_entity in query]

        return iter(data)


class SchoolRatingRepository(
    base_repository.SQLBaseRepository[
        domain_school.SchoolRating,
        db_model_school.SchoolRatingDBModel,
    ],
    PBatchCRUDRepository[domain_school.SchoolRating],
):
    _model = db_model_school.SchoolRatingDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_school.SchoolRatingDBModel,
        **kwargs: t.Any,
    ) -> domain_school.SchoolRating:
        return domain_school.SchoolRating(
            id=domain_school.SchoolRatingId.from_uuid(db_entity.id),
            school_id=domain_school.SchoolId.from_uuid(db_entity.school_id),
            rating=domain_school.Rating(db_entity.rating) if db_entity.rating else None,
            date_of_inspection=db_entity.date_of_inspection,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_school.SchoolRating) -> dict[str, t.Any]:
        entity = entity.update_version()
        return {
            "school_id": entity.school_id.value,
            "rating": entity.rating,
            "date_of_inspection": entity.date_of_inspection,
        }

    def create_mapping(
        self, entity: domain_school.SchoolRating
    ) -> db_model_school.SchoolRatingDBModel:
        return self._model(
            id=entity.id.value,
            school_id=entity.school_id.value,
            rating=entity.rating,
            date_of_inspection=entity.date_of_inspection,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )

    def upsert_many(self, entities: t.Iterable[domain_school.SchoolRating]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_school_ratings_ids = sa.select(self._model.id).where(
                    sa.or_(
                        self._model.id.in_([entity.id.value for entity in batch]),
                        sa.tuple_(
                            self._model.school_id,
                            self._model.date_of_inspection,
                            self._model.rating,
                        ).in_(
                            [
                                (entity.school_id.value, entity.date_of_inspection, entity.rating)
                                for entity in batch
                            ]
                        ),
                    )
                )
                existing_school_ratings_ids = {
                    row[0] for row in self.session.execute(existing_school_ratings_ids)
                }

                existing_school_ratings = [
                    entity for entity in batch if entity.id.value in existing_school_ratings_ids
                ]
                new_school_ratings = [
                    entity for entity in batch if entity.id.value not in existing_school_ratings_ids
                ]

            # Update existing buildings
            self.update_many(existing_school_ratings, allow_none=False)
            # Create new buildings
            self.create_many(new_school_ratings)
