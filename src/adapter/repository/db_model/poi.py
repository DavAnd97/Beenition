import typing as t

import sqlalchemy as sa
from geoalchemy2 import Geography, Geometry, WKBElement
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model


class POIDBModel(base_model.SQLBaseModel):
    __tablename__ = "poi"
    name: sa_orm.Mapped[str]
    location: sa_orm.Mapped[WKBElement | None] = sa_orm.mapped_column(
        Geometry(geometry_type="POINT"), nullable=True, default=None
    )
    category: sa_orm.Mapped[str]
    sub_category: sa_orm.Mapped[list[str]] = sa.Column(sa.ARRAY(sa.String), nullable=False)  # type: ignore

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any]:
        """Define the table arguments for the BuildingDBModel table."""
        return (
            sa.Index(
                "idx_poi_geo_location",
                sa.cast(cls.location, Geography(geometry_type=None, srid=None)),  # type: ignore
                postgresql_using="gist",
            ),
        )
