import typing as t
import uuid

import sqlalchemy as sa
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model


class ETLFileDBModel(base_model.SQLBaseModel):
    __tablename__ = "etl_file"

    file_name: sa_orm.Mapped[str]
    file_hash: sa_orm.Mapped[str] = sa_orm.mapped_column(sa.String, index=True)
    status: sa_orm.Mapped[str]
    etl_job_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(
        sa.ForeignKey("etl_job.id", ondelete="CASCADE")
    )
    etl_job: sa_orm.Mapped["ETLJobDBModel"] = sa_orm.relationship(
        "ETLJobDBModel", back_populates="etl_files"
    )


class ETLJobDBModel(base_model.SQLBaseModel):
    __tablename__ = "etl_job"

    name: sa_orm.Mapped[str]
    etl_metadata: sa_orm.Mapped[dict[str, t.Any]]
    status: sa_orm.Mapped[str]
    etl_files: sa_orm.Mapped[list["ETLFileDBModel"]] = sa_orm.relationship(
        "ETLFileDBModel", back_populates="etl_job"
    )
