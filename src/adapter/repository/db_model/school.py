import datetime
import typing as t
import uuid

import sqlalchemy as sa
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model

if t.TYPE_CHECKING:
    from src.adapter.repository.db_model import BuildingDBModel


class SchoolDBModel(base_model.SQLBaseModel):
    __tablename__ = "school"

    building_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(sa.ForeignKey("building.id"))
    building: sa_orm.Mapped["BuildingDBModel"] = sa_orm.relationship(
        "BuildingDBModel", back_populates="schools"
    )
    name: sa_orm.Mapped[str | None]
    school_type_group: sa_orm.Mapped[str | None]
    registration_number: sa_orm.Mapped[str | None] = sa_orm.mapped_column(index=True)
    school_open: sa_orm.Mapped[str | None]
    open_date: sa_orm.Mapped[datetime.datetime | None]
    close_date: sa_orm.Mapped[datetime.datetime | None]
    school_type: sa_orm.Mapped[str | None]
    min_age: sa_orm.Mapped[int | None]
    max_age: sa_orm.Mapped[int | None]
    boarding: sa_orm.Mapped[str | None]
    has_nursery: sa_orm.Mapped[bool | None]
    has_sixth_form: sa_orm.Mapped[bool | None]
    gender: sa_orm.Mapped[str | None]
    religious_ethos: sa_orm.Mapped[str | None]
    religious_character: sa_orm.Mapped[str | None]
    has_special_classes: sa_orm.Mapped[bool | None]
    school_capacity: sa_orm.Mapped[int | None]
    number_of_pupils: sa_orm.Mapped[int | None]
    number_of_boys: sa_orm.Mapped[int | None]
    number_of_girls: sa_orm.Mapped[int | None]
    school_website: sa_orm.Mapped[str | None]
    telephone: sa_orm.Mapped[str | None]
    sen1: sa_orm.Mapped[str | None]
    sen2: sa_orm.Mapped[str | None]
    sen3: sa_orm.Mapped[str | None]
    sen4: sa_orm.Mapped[str | None]
    sen5: sa_orm.Mapped[str | None]
    sen6: sa_orm.Mapped[str | None]
    sen7: sa_orm.Mapped[str | None]
    sen8: sa_orm.Mapped[str | None]
    sen9: sa_orm.Mapped[str | None]
    sen10: sa_orm.Mapped[str | None]
    sen11: sa_orm.Mapped[str | None]
    sen12: sa_orm.Mapped[str | None]
    sen13: sa_orm.Mapped[str | None]
    school_rating_type: sa_orm.Mapped[str]
    next_inspection_date: sa_orm.Mapped[datetime.datetime | None]
    ratings: sa_orm.Mapped[list["SchoolRatingDBModel"]] = sa_orm.relationship(
        "SchoolRatingDBModel", back_populates="school"
    )


class SchoolRatingDBModel(base_model.SQLBaseModel):
    __tablename__ = "school_rating"

    school_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(sa.ForeignKey("school.id"))
    rating: sa_orm.Mapped[str | None]
    date_of_inspection: sa_orm.Mapped[datetime.datetime | None]
    school: sa_orm.Mapped["SchoolDBModel"] = sa_orm.relationship(
        "SchoolDBModel", back_populates="ratings"
    )
