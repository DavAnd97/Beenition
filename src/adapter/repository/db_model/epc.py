import datetime
import typing as t
import uuid

import sqlalchemy as sa
from sqlalchemy import orm as sa_orm

from src.adapter.repository.db_model import base as base_model

if t.TYPE_CHECKING:
    from src.adapter.repository.db_model import BuildingDBModel


class EpcDBModel(base_model.SQLBaseModel):
    __tablename__ = "epc"

    building_id: sa_orm.Mapped[uuid.UUID] = sa_orm.mapped_column(
        sa.UUID, sa.ForeignKey("building.id"), nullable=False
    )
    building: sa_orm.Mapped["BuildingDBModel"] = sa_orm.relationship(back_populates="epcs")

    current_energy_rating: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    potential_energy_rating: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    current_energy_efficiency: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    potential_energy_efficiency: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    property_type: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    built_form: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    inspection_date: sa_orm.Mapped[datetime.datetime | None] = sa_orm.mapped_column(
        sa.DateTime, nullable=True
    )
    local_authority: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    constituency: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    county: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    lodgement_date: sa_orm.Mapped[datetime.datetime | None] = sa_orm.mapped_column(
        sa.DateTime, nullable=True
    )
    transaction_type: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    environment_impact_current: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    environment_impact_potential: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    energy_consumption_current: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    energy_consumption_potential: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    co2_emissions_current: sa_orm.Mapped[float | None] = sa_orm.mapped_column(
        sa.Float, nullable=True
    )
    co2_emiss_curr_per_floor_area: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    co2_emissions_potential: sa_orm.Mapped[float | None] = sa_orm.mapped_column(
        sa.Float, nullable=True
    )
    lighting_cost_current: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    lighting_cost_potential: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    heating_cost_current: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    heating_cost_potential: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    hot_water_cost_current: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    hot_water_cost_potential: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    total_floor_area: sa_orm.Mapped[float | None] = sa_orm.mapped_column(sa.Float, nullable=True)
    energy_tariff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mains_gas_flag: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    floor_level: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    flat_top_storey: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    flat_storey_count: sa_orm.Mapped[int | None] = sa_orm.mapped_column(sa.Integer, nullable=True)
    main_heating_controls: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    multi_glaze_proportion: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    glazed_type: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    glazed_area: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    extension_count: sa_orm.Mapped[int | None] = sa_orm.mapped_column(sa.Integer, nullable=True)
    number_habitable_rooms: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    number_heated_rooms: sa_orm.Mapped[int | None] = sa_orm.mapped_column(sa.Integer, nullable=True)
    low_energy_lighting: sa_orm.Mapped[int | None] = sa_orm.mapped_column(sa.Integer, nullable=True)
    number_open_fireplaces: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    hotwater_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    hot_water_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    hot_water_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    floor_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    floor_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    floor_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    windows_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    windows_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    windows_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    walls_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    walls_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    walls_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    secondheat_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    sheating_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    sheating_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    roof_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    roof_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    roof_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mainheat_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mainheat_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mainheat_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mainheatcont_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    mainheatc_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    mainheatc_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    lighting_description: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    lighting_energy_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    lighting_env_eff: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    main_fuel: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    wind_turbine_count: sa_orm.Mapped[int | None] = sa_orm.mapped_column(sa.Integer, nullable=True)
    heat_loss_corridor: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    unheated_corridor_length: sa_orm.Mapped[float | None] = sa_orm.mapped_column(
        sa.Float, nullable=True
    )
    floor_height: sa_orm.Mapped[float | None] = sa_orm.mapped_column(sa.Float, nullable=True)
    photo_supply: sa_orm.Mapped[float | None] = sa_orm.mapped_column(sa.Float, nullable=True)
    solar_water_heating_flag: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    mechanical_ventilation: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    construction_age_band: sa_orm.Mapped[str | None] = sa_orm.mapped_column(
        sa.String, nullable=True
    )
    lodgement_datetime: sa_orm.Mapped[datetime.datetime | None] = sa_orm.mapped_column(
        sa.DateTime, nullable=True
    )
    tenure: sa_orm.Mapped[str | None] = sa_orm.mapped_column(sa.String, nullable=True)
    fixed_lighting_outlets_count: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
    low_energy_fixed_light_count: sa_orm.Mapped[int | None] = sa_orm.mapped_column(
        sa.Integer, nullable=True
    )
