import typing as t
import uuid

import sqlalchemy as sa
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model


class FileDBModel(base_model.SQLBaseModel):
    __tablename__ = "file"

    storage_path: sa_orm.Mapped[str] = sa_orm.mapped_column()
    storage_type: sa_orm.Mapped[str] = sa_orm.mapped_column()
    file_type: sa_orm.Mapped[str] = sa_orm.mapped_column()
    extension: sa_orm.Mapped[str] = sa_orm.mapped_column()
    model_entity_prefix_ref: sa_orm.Mapped[str] = sa_orm.mapped_column()
    model_entity_uuid_ref: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column()
    file_metadata: sa_orm.Mapped[dict[str, t.Any]] = sa_orm.mapped_column(sa.JSON)
    file_hash: sa_orm.Mapped[str]
    active: sa_orm.Mapped[bool]

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any]:
        """Define the table arguments for the FileDBModel table."""
        return (
            sa.Index(
                "idx_file_entity_matching",
                cls.model_entity_uuid_ref,
                cls.model_entity_prefix_ref,
            ),
        )
