import datetime
import typing as t
import uuid

import sqlalchemy as sa
from geoalchemy2 import Geography, Geometry, WKBElement
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model
from src.adapter.repository.db_model.base import PydanticType
from src.domain.house import (
    EPCRating,
    OnTheMarketHouseHouseTags,
)
from src.domain.location import Address

if t.TYPE_CHECKING:
    from src.adapter.repository.db_model import BuildingDBModel


class HouseDBModel(base_model.SQLBaseModel):
    __tablename__ = "house"

    building_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(
        sa.UUID, sa.ForeignKey("building.id")
    )
    building: sa_orm.Mapped["BuildingDBModel"] = sa_orm.relationship(back_populates="houses")
    house_type: sa_orm.Mapped[str]
    new_build: sa_orm.Mapped[bool | None]
    hold_type: sa_orm.Mapped[str]

    transactions: sa_orm.Mapped[list["HouseTransactionDBModel"]] = sa_orm.relationship(
        back_populates="house"
    )
    on_the_market: sa_orm.Mapped["OnTheMarketHouseDBModel"] = sa_orm.relationship(
        back_populates="house", uselist=False
    )


class HouseTransactionDBModel(base_model.SQLBaseModel):
    __tablename__ = "house_transaction"

    house_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(
        sa.UUID, sa.ForeignKey(HouseDBModel.id)
    )
    house: sa_orm.Mapped[HouseDBModel] = sa_orm.relationship(back_populates="transactions")
    transaction_type: sa_orm.Mapped[str]
    price: sa_orm.Mapped[float]
    currency: sa_orm.Mapped[str]
    date: sa_orm.Mapped[datetime.datetime]


class OnTheMarketHouseDBModel(base_model.SQLBaseModel):
    __tablename__ = "on_the_market_house"

    house_id: sa_orm.Mapped[uuid.UUID | None] = sa_orm.mapped_column(
        sa.ForeignKey(HouseDBModel.id), nullable=True
    )
    house: sa_orm.Mapped[HouseDBModel] = sa_orm.relationship(back_populates="on_the_market")
    description: sa_orm.Mapped[str | None]
    agent_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(sa.ForeignKey("agent.id"))
    agent: sa_orm.Mapped["AgentDBModel"] = sa_orm.relationship(back_populates="on_the_market")
    live: sa_orm.Mapped[bool]
    transaction_type: sa_orm.Mapped[str]
    epc_rating: EPCRating | None = sa.Column(PydanticType(EPCRating), nullable=True)  # type: ignore
    price: sa_orm.Mapped[float | None]
    payment_currency: sa_orm.Mapped[str | None]
    address: Address = sa.Column(PydanticType(Address))  # type: ignore
    address_searchable: sa_orm.Mapped[str] = sa_orm.mapped_column(sa.String, index=True)
    bedrooms: sa_orm.Mapped[int | None]
    bathrooms: sa_orm.Mapped[int | None]
    location: sa_orm.Mapped[WKBElement] = sa_orm.mapped_column(Geometry(geometry_type="POINT"))
    tags: OnTheMarketHouseHouseTags | None = sa.Column(
        PydanticType(OnTheMarketHouseHouseTags), nullable=True
    )  # type: ignore
    epc_rating_image: sa_orm.Mapped[uuid.UUID | None] = sa_orm.mapped_column(
        sa.ForeignKey("file.id"), nullable=True
    )
    price_tbd: sa_orm.Mapped[bool]
    payment_duration: sa_orm.Mapped[str | None]
    hold_type: sa_orm.Mapped[str | None]
    floor_plan_image: sa_orm.Mapped[uuid.UUID | None] = sa_orm.mapped_column(
        sa.ForeignKey("file.id"), nullable=True
    )
    site_url: sa_orm.Mapped[str | None]
    generated_description: sa_orm.Mapped[str | None]

    @sa_orm.declared_attr.directive
    @classmethod
    def __table_args__(cls) -> tuple[t.Any, ...]:
        """Define the table arguments for the BuildingDBModel table."""
        return (
            sa.Index(
                "idx_on_the_market_house_geo_location",
                sa.cast(cls.location, Geography(geometry_type=None, srid=None)),  # type: ignore
                postgresql_using="gist",
            ),
        )


class AgentDBModel(base_model.SQLBaseModel):
    __tablename__ = "agent"

    name: sa_orm.Mapped[str]
    phone_contact: sa_orm.Mapped[str]
    address: Address = sa.Column(PydanticType(Address))  # type: ignore
    logo: sa_orm.Mapped[uuid.UUID | None] = sa_orm.mapped_column(
        sa.ForeignKey("file.id"), nullable=True
    )
    on_the_market: sa_orm.Mapped[list[OnTheMarketHouseDBModel]] = sa_orm.relationship(
        back_populates="agent"
    )
