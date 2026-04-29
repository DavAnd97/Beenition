import enum
import typing as t
import uuid

import pydantic

from src.domain import base_entity
from src.domain.types import URI


class StorageType(enum.StrEnum):
    GCP = enum.auto()


class FileType(enum.StrEnum):
    Image = enum.auto()
    PDF = enum.auto()


class FileId(base_entity.BaseEntityId):
    entity_id_prefix = "file"


class File(base_entity.BaseEntity[FileId]):
    storage_path: URI
    storage_type: StorageType
    file_type: FileType
    extension: str
    model_entity_prefix_ref: str
    model_entity_uuid_ref: uuid.UUID
    file_hash: str
    active: bool

    metadata: dict[str, t.Any] | None = pydantic.Field(default=None)
