import datetime
import typing as t

import sqlalchemy as sa
from geoalchemy2 import Geography, Geometry, WKBElement
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model


class CrimeDBModel(base_model.SQLBaseModel):
    __tablename__ = "crime"

    location: sa_orm.Mapped[WKBElement] = sa_orm.mapped_column(
        Geometry(geometry_type="POINT"),
    )
    registration_number: sa_orm.Mapped[str] = sa_orm.mapped_column(
        sa.String, nullable=False, index=True, unique=True
    )
    crime_type: sa_orm.Mapped[str] = sa_orm.mapped_column(sa.String, nullable=False)
    reported_at: sa_orm.Mapped[datetime.datetime] = sa_orm.mapped_column(
        sa.DateTime, nullable=False
    )

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any, ...]:
        """Define the table arguments for the BuildingDBModel table."""
        return (
            sa.Index(
                "idx_crime_geo_location",
                sa.cast(cls.location, Geography(geometry_type=None, srid=None)),  # type: ignore
                postgresql_using="gist",
            ),
        )
