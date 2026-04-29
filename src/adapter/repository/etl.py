import datetime
import typing as t

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import etl as db_model_etl
from src.domain import etl as domain_etl
from src.domain.etl import ETLStatus


class ETLJobRepository(
    base_repository.SQLBaseRepository[
        domain_etl.ETLJob,
        db_model_etl.ETLJobDBModel,
    ]
):
    _model = db_model_etl.ETLJobDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_etl.ETLJobDBModel,
        **kwargs: t.Any,
    ) -> domain_etl.ETLJob:
        return domain_etl.ETLJob(
            id=domain_etl.ETLJobId.from_uuid(db_entity.id),
            name=db_entity.name,
            metadata=db_entity.etl_metadata,
            status=ETLStatus(db_entity.status),
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_etl.ETLJob) -> dict[str, t.Any]:
        return {
            "name": entity.name,
            "etl_metadata": entity.metadata,
            "status": entity.status,
            "version": entity.version,
        }

    def create_mapping(self, entity: domain_etl.ETLJob) -> db_model_etl.ETLJobDBModel:
        return self._model(
            id=entity.id.value,
            name=entity.name,
            etl_metadata=entity.metadata,
            status=entity.status,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )


class ETLFileRepository(
    base_repository.SQLBaseRepository[
        domain_etl.ETLFile,
        db_model_etl.ETLFileDBModel,
    ]
):
    _model = db_model_etl.ETLFileDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_etl.ETLFileDBModel,
        **kwargs: t.Any,
    ) -> domain_etl.ETLFile:
        return domain_etl.ETLFile(
            id=domain_etl.ETLFileId.from_uuid(db_entity.id),
            file_name=db_entity.file_name,
            file_hash=db_entity.file_hash,
            status=ETLStatus(db_entity.status),
            etl_job_id=domain_etl.ETLJobId.from_uuid(db_entity.etl_job_id),
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_etl.ETLFile) -> dict[str, t.Any]:
        return {
            "file_name": entity.file_name,
            "file_hash": entity.file_hash,
            "status": entity.status,
            "etl_job_id": entity.etl_job_id.value,
            "version": entity.version,
        }

    def create_mapping(self, entity: domain_etl.ETLFile) -> db_model_etl.ETLFileDBModel:
        return self._model(
            id=entity.id.value,
            file_name=entity.file_name,
            file_hash=entity.file_hash,
            status=entity.status,
            etl_job_id=entity.etl_job_id.value,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )
