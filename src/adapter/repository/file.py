import datetime
import typing as t

import src.adapter.repository.db_model.file as db_model_file
import src.domain.file as domain_file
from src.adapter.repository import base as base_repository
from src.domain.types import URI


class FileRepository(
    base_repository.SQLBaseRepository[
        domain_file.File,
        db_model_file.FileDBModel,
    ]
):
    _model = db_model_file.FileDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_file.FileDBModel,
        **kwargs: t.Any,
    ) -> domain_file.File:
        return domain_file.File(
            id=domain_file.FileId.from_uuid(db_entity.id),
            storage_path=URI(db_entity.storage_path),
            storage_type=domain_file.StorageType(db_entity.storage_type),
            file_type=domain_file.FileType(db_entity.file_type),
            extension=db_entity.extension,
            model_entity_prefix_ref=db_entity.model_entity_prefix_ref,
            model_entity_uuid_ref=db_entity.model_entity_uuid_ref,
            metadata=db_entity.file_metadata,
            file_hash=db_entity.file_hash,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
            active=db_entity.active,
        )

    def update_mapping(self, entity: domain_file.File) -> dict[str, t.Any]:
        return {
            "storage_path": entity.storage_path,
            "storage_type": entity.storage_type,
            "file_type": entity.file_type,
            "extension": entity.extension,
            "model_entity_prefix_ref": entity.model_entity_prefix_ref,
            "model_entity_uuid_ref": entity.model_entity_uuid_ref,
            "file_metadata": entity.metadata,
            "file_hash": entity.file_hash,
            "active": entity.active,
        }

    def create_mapping(self, entity: domain_file.File) -> db_model_file.FileDBModel:
        return self._model(
            id=entity.id.value,
            storage_path=entity.storage_path,
            storage_type=entity.storage_type,
            file_type=entity.file_type,
            extension=entity.extension,
            file_hash=entity.file_hash,
            model_entity_prefix_ref=entity.model_entity_prefix_ref,
            model_entity_uuid_ref=entity.model_entity_uuid_ref,
            file_metadata=entity.metadata,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
            active=entity.active,
        )
