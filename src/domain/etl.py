import enum
import typing as t

from pydantic import BaseModel

from src.domain import base_entity
from src.domain import house as domain_house
from src.domain import location as domain_location


class ETLStatus(enum.StrEnum):
    """Status of the ETL job."""

    CREATED = enum.auto()
    RUNNING = enum.auto()
    SUCCESS = enum.auto()
    FAILED = enum.auto()


class ETLJobId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "etl_job"


class ETLJob(base_entity.BaseEntity[ETLJobId]):
    name: str
    metadata: dict[str, t.Any]
    status: ETLStatus

    def fail(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.FAILED})

    def complete(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.SUCCESS})

    def running(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.RUNNING})


class ETLFileId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "etl_file"


class ETLFile(base_entity.BaseEntity[ETLFileId]):
    """A model to represent processing of a file so we can keep track of what we have processed."""

    file_name: str
    file_hash: str
    status: ETLStatus
    etl_job_id: ETLJobId

    def fail(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.FAILED})

    def complete(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.SUCCESS})

    def running(self) -> t.Self:
        return self.model_copy(update={"status": ETLStatus.RUNNING})


class ETLMixin(BaseModel):
    etl_job_id: ETLJobId


class ETLHouse(ETLMixin, domain_house.House): ...


class ETLHouseTransaction(ETLMixin, domain_house.HouseTransaction): ...


class ETLPostcodeLookupId(ETLMixin, domain_location.PostcodeLookup): ...
