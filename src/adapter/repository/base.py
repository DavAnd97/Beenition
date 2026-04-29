import abc
import typing as t
import uuid

import pydantic
import sqlalchemy as sa
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model.base import SQLBaseModel
from src.domain.base_entity import BaseEntity, BaseEntityId
from src.usecase.protocol.repo import entity as entity_protocol
from src.usecase.protocol.repo.entity import EntityModel

DomainModel = t.TypeVar("DomainModel", bound=BaseEntity[BaseEntityId])


DBModel = t.TypeVar("DBModel", bound=SQLBaseModel)


class SQLBase(t.Generic[DBModel, DomainModel]):
    _model: type[DBModel]

    def __init__(self, session: sa_orm.Session) -> None:
        self.session = session
        super().__init__()

    def _entity_as_db_dict(self, entity: DomainModel) -> dict[str, t.Any]:
        data = entity.model_dump()
        if "id" in data and isinstance(data["id"], BaseEntityId):
            data["id"] = data["id"].value  # Convert BaseEntityId to UUID
        return data

    @abc.abstractmethod
    def _map_db_model_to_entity(self, db_entity: DBModel, **kwargs: t.Any) -> DomainModel:
        raise NotImplementedError


class SQLBaseRepository(
    entity_protocol.PCRUDRepository[DomainModel],
    SQLBase[DBModel, DomainModel],
    abc.ABC,
):
    MAX_BATCH_SIZE = 50_000

    @abc.abstractmethod
    def create_mapping(self, entity: EntityModel) -> DBModel: ...

    @abc.abstractmethod
    def update_mapping(self, entity: EntityModel) -> dict[str, t.Any]: ...

    def create(self, entity: DomainModel) -> DomainModel:
        db_entity = self.create_mapping(entity)
        with self.session.begin():
            self.session.add(db_entity)
            return self._map_db_model_to_entity(db_entity=db_entity)

    def create_many(self, entities: t.Iterable[EntityModel]) -> None:
        with self.session.begin():
            counter = 0
            entities_to_create = []
            for entity in entities:
                if counter >= self.MAX_BATCH_SIZE:
                    self.session.add_all(entities_to_create)
                    self.session.flush()
                    entities_to_create = []
                    counter = 0
                db_entity = self.create_mapping(entity)
                entities_to_create.append(db_entity)
                counter += 1
            self.session.add_all(entities_to_create)
            self.session.flush()

    @t.override
    def update(self, entity: DomainModel) -> DomainModel:
        updated_entity = entity.update_version()
        values = self.update_mapping(updated_entity)
        return self._update(domain_entity=updated_entity, values=values)

    def _update(self, domain_entity: DomainModel, values: dict[str, t.Any]) -> DomainModel:
        with self.session.begin():
            query = (
                sa.update(self._model)
                .filter_by(
                    id=domain_entity.id.value, version=domain_entity.version - 1
                )  # Get the previous version
                .values(**values)
                .returning(self._model)
            )

            result = self.session.execute(query)
            db_entity = result.scalar_one_or_none()

            if not db_entity:
                msg = (
                    f"Could not find entity {domain_entity}, "
                    f"the entity might have been updated by another process."
                )
                raise ValueError(msg)
            return self._map_db_model_to_entity(db_entity=db_entity)

    @t.override
    def delete(self, id: BaseEntityId) -> None:
        with self.session.begin():
            stmt = sa.delete(self._model).where(self._model.id == id.value)
            self.session.execute(stmt)

    def _clean_kwargs(self, kwargs: dict[str, t.Any]) -> dict[str, t.Any]:
        cleaned_kwargs = {}
        for key, value in kwargs.items():
            if isinstance(value, pydantic.BaseModel):
                cleaned_kwargs[key] = value.model_dump_json()
            else:
                cleaned_kwargs[key] = value
        return cleaned_kwargs

    @t.override
    def get(self, **kwargs: t.Any) -> DomainModel | None:
        data = list(self.list(**kwargs))
        if len(data) == 0:
            return None
        if len(data) > 1:
            raise RuntimeError("Multiple entities found")
        return data[0]

    @t.override
    def list(self, **kwargs: t.Any) -> t.Iterator[DomainModel]:
        with self.session.begin():
            # Check if kwargs contain limit and offset
            limit = kwargs.pop("limit", None)
            offset = kwargs.pop("offset", None)
            cleaned_kwargs = self._clean_kwargs(kwargs)

            stmt = sa.select(self._model).filter_by(**cleaned_kwargs).limit(limit).offset(offset)

            results = list(self.session.execute(stmt).scalars().all())
            data = [self._map_db_model_to_entity(db_entity=db_entity) for db_entity in results]
        return iter(data)

    @t.override
    def get_by_id(self, id: BaseEntityId) -> DomainModel | None:
        with self.session.begin():
            stmt = sa.select(self._model).where(self._model.id == id.value)
            db_entity = self.session.execute(stmt).scalar_one_or_none()
            return None if db_entity is None else self._map_db_model_to_entity(db_entity=db_entity)

    @t.override
    def update_many(self, entities: t.Iterable[DomainModel], *, allow_none: bool = False) -> None:
        with self.session.begin():
            updates = []
            for index, entity in enumerate(entities):
                updated_entity = entity.update_version()
                values = self.update_mapping(updated_entity)
                # Add id to the values to filter the entity
                values["id"] = updated_entity.id.value

                if not allow_none:
                    # Remove all values that are None
                    values = {key: value for key, value in values.items() if value is not None}

                updates.append(values)
                if index % self.MAX_BATCH_SIZE == 0 and index > 0:
                    self.session.bulk_update_mappings(self._model, updates)  # type: ignore
                    updates = []
            if len(updates) > 0:
                self.session.bulk_update_mappings(self._model, updates)  # type: ignore


class SQLBatchCRUDRepository(
    SQLBaseRepository[DomainModel, DBModel],
    entity_protocol.PBatchCRUDRepository[DomainModel],
):
    def _get_all_existing_entities_ids(
        self, entities: t.Iterable[EntityModel], matching_columns: list[str]
    ) -> list[uuid.UUID]:
        with self.session.begin():
            stmt = sa.select(self._model).where(
                sa.or_(
                    *[
                        getattr(self._model, column).in_(
                            [getattr(entity, column) for entity in entities]
                        )
                        for column in matching_columns
                    ]
                )
            )
            results = list(self.session.execute(stmt).scalars().all())
            return [result.id for result in results]
