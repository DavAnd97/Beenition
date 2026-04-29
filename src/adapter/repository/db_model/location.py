import typing as t

import sqlalchemy as sa
from geoalchemy2 import Geography, Geometry, WKBElement
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model
from src.domain import location as domain_location

if t.TYPE_CHECKING:
    from src.adapter.repository.db_model import EpcDBModel, HouseDBModel, SchoolDBModel


class PostcodeLookupDBModel(base_model.SQLBaseModel):
    __tablename__ = "postcode_lookup"

    postcode: sa_orm.Mapped[str] = sa_orm.mapped_column(index=True)
    location: sa_orm.Mapped[WKBElement] = sa_orm.mapped_column(
        Geometry(geometry_type="POINT"), nullable=True
    )
    country: sa_orm.Mapped[domain_location.Country]

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any]:
        """Define the table arguments for the BuildingDBModel table."""
        return (
            sa.Index(
                "idx_postcode_geo_location",
                sa.cast(cls.location, Geography(geometry_type=None, srid=None)),  # type: ignore
                postgresql_using="gist",
            ),
        )


class BuildingDBModel(base_model.SQLBaseModel):
    __tablename__ = "building"

    house_number: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    street: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    county: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    locality: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    town_city: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    district: sa_orm.Mapped[str | None] = sa_orm.mapped_column(nullable=True, default=None)
    postcode: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        index=True, nullable=True, default=None
    )
    country: sa_orm.Mapped[domain_location.Country | None] = sa_orm.mapped_column(nullable=True)
    location: sa_orm.Mapped[WKBElement | None] = sa_orm.mapped_column(
        Geometry(geometry_type="POINT"), nullable=True, default=None
    )
    polygons: sa_orm.Mapped[WKBElement | None] = sa_orm.mapped_column(
        Geometry(geometry_type="MULTIPOLYGON"), nullable=True, default=None
    )
    registration_number: sa_orm.Mapped[str] = sa_orm.mapped_column(index=True)
    houses: sa_orm.Mapped[list["HouseDBModel"]] = sa_orm.relationship(back_populates="building")
    epcs: sa_orm.Mapped[list["EpcDBModel"]] = sa_orm.relationship(back_populates="building")
    schools: sa_orm.Mapped[list["SchoolDBModel"]] = sa_orm.relationship(back_populates="building")

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any, ...]:
        """Define the table arguments for the BuildingDBModel table."""
        return sa.Index("idx_registration_number_id", cls.registration_number, cls.id), sa.Index(
            "idx_building_location",
            sa.cast(cls.location, Geography(geometry_type=None, srid=None)),  # type: ignore
            postgresql_using="gist",
        )
