import datetime
import typing as t
import uuid

import pydantic
import sqlalchemy as sa
from sqlalchemy import orm as sa_orm
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import AbstractConcreteBase

from src.common.time import utc_now_datetime


class Base(sa_orm.DeclarativeBase):
    type_annotation_map: t.ClassVar = {
        dict[str, t.Any]: JSONB,
    }


class PydanticType(sa.types.TypeDecorator):  # type: ignore[type-arg]
    """Credits: https://roman.pt/posts/pydantic-in-sqlalchemy-fields/."""

    impl = JSONB
    cache_ok = True

    def __init__(self, pydantic_type: type[pydantic.BaseModel]) -> None:
        super().__init__()
        self.pydantic_type = pydantic_type

    @t.override
    def process_bind_param(
        self, value: pydantic.BaseModel | None, dialect: sa.Dialect
    ) -> str | None:
        return value.model_dump_json() if value else None

    @t.override
    def process_result_value(
        self, value: str | None, dialect: sa.Dialect
    ) -> pydantic.BaseModel | None:
        return self.pydantic_type.model_validate_json(value) if value else None


class SQLBaseModel(AbstractConcreteBase, Base):
    id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(
        primary_key=True, unique=True, index=True, nullable=False
    )
    updated_at: sa_orm.Mapped[datetime.datetime] = sa_orm.mapped_column(
        default=utc_now_datetime, onupdate=utc_now_datetime
    )
    created_at: sa_orm.Mapped[datetime.datetime] = sa_orm.mapped_column(default=utc_now_datetime)
    version: sa_orm.Mapped[int]
