import typing as t

import pydantic

from src.domain.base_entity import BaseEntityId

EntityModel = t.TypeVar("EntityModel", bound=pydantic.BaseModel)
EntityModel_co = t.TypeVar("EntityModel_co", bound=pydantic.BaseModel, covariant=True)


class PCreateEntity(t.Protocol[EntityModel]):
    def create(self, entity: EntityModel) -> EntityModel: ...


class PListEntity(t.Protocol[EntityModel_co]):
    def list(self, **kwargs: t.Any) -> t.Iterator[EntityModel_co]: ...


class PGetEntityById(t.Protocol[EntityModel_co]):
    def get_by_id(self, id: BaseEntityId) -> EntityModel_co | None: ...


class PGetEntity(t.Protocol[EntityModel_co]):
    def get(self, **kwargs: t.Any) -> EntityModel_co | None: ...


class PDeleteEntity(t.Protocol):
    def delete(self, id: BaseEntityId) -> None: ...


class PUpdateEntity(t.Protocol[EntityModel]):
    def update(self, entity: EntityModel) -> EntityModel: ...


class PCreateManyEntity(t.Protocol[EntityModel]):
    def create_many(self, entities: t.Iterable[EntityModel]) -> None: ...


class PUpdateManyEntity(t.Protocol[EntityModel]):
    def update_many(
        self, entities: t.Iterable[EntityModel], *, allow_none: bool = False
    ) -> None: ...


class PCRUDRepository(
    PCreateEntity[EntityModel],
    PListEntity[EntityModel],
    PGetEntityById[EntityModel],
    PGetEntity[EntityModel],
    PUpdateEntity[EntityModel],
    PCreateManyEntity[EntityModel],
    PUpdateManyEntity[EntityModel],
    PDeleteEntity,
    t.Protocol,
): ...


class PUpsertManyEntity(t.Protocol[EntityModel]):
    def upsert_many(self, entities: t.Iterable[EntityModel]) -> None: ...


class PBatchCRUDRepository(
    PCRUDRepository[EntityModel], PUpsertManyEntity[EntityModel], t.Protocol
): ...


class PSearchEntity(t.Protocol[EntityModel_co]):
    def search(self, **kwargs: t.Any) -> t.Iterator[EntityModel_co]: ...
