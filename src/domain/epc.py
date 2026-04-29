from datetime import datetime

from pydantic import Field

from src.domain import base_entity
from src.domain.location import BuildingId


class EpcId(base_entity.BaseEntityId):
    """Unique identifier of the EPC."""

    entity_id_prefix = "epc"


class Epc(base_entity.BaseEntity[EpcId]):
    building_id: BuildingId = Field(
        description="Unique identifier of the building the EPC is associated with"
    )
    current_energy_rating: str | None = Field(
        default=None, description="Current energy rating of the property"
    )
    potential_energy_rating: str | None = Field(
        default=None, description="Potential energy rating of the property"
    )
    current_energy_efficiency: int | None = Field(
        default=None, description="Current energy efficiency rating"
    )
    potential_energy_efficiency: int | None = Field(
        default=None, description="Potential energy efficiency rating"
    )
    property_type: str | None = Field(default=None, description="Type of the property")
    built_form: str | None = Field(default=None, description="Built form of the property")
    inspection_date: datetime | None = Field(default=None, description="Date of inspection")
    local_authority: str | None = Field(default=None, description="Local authority of the property")
    constituency: str | None = Field(default=None, description="Constituency of the property")
    county: str | None = Field(default=None, description="County of the property")
    lodgement_date: datetime | None = Field(default=None, description="Lodgement date of the data")
    transaction_type: str | None = Field(default=None, description="Type of transaction")
    environment_impact_current: int | None = Field(
        default=None, description="Current environmental impact score"
    )
    environment_impact_potential: int | None = Field(
        default=None, description="Potential environmental impact score"
    )
    energy_consumption_current: int | None = Field(
        default=None, description="Current energy consumption"
    )
    energy_consumption_potential: int | None = Field(
        default=None, description="Potential energy consumption"
    )
    co2_emissions_current: float | None = Field(default=None, description="Current CO2 emissions")
    co2_emiss_curr_per_floor_area: int | None = Field(
        default=None, description="Current CO2 emissions per floor area"
    )
    co2_emissions_potential: float | None = Field(
        default=None, description="Potential CO2 emissions"
    )
    lighting_cost_current: int | None = Field(default=None, description="Current lighting cost")
    lighting_cost_potential: int | None = Field(default=None, description="Potential lighting cost")
    heating_cost_current: int | None = Field(default=None, description="Current heating cost")
    heating_cost_potential: int | None = Field(default=None, description="Potential heating cost")
    hot_water_cost_current: int | None = Field(default=None, description="Current hot water cost")
    hot_water_cost_potential: int | None = Field(
        default=None, description="Potential hot water cost"
    )
    total_floor_area: float | None = Field(
        default=None, description="Total floor area of the property"
    )
    energy_tariff: str | None = Field(default=None, description="Energy tariff type")
    mains_gas_flag: str | None = Field(
        default=None, description="Flag indicating availability of mains gas"
    )
    floor_level: str | None = Field(default=None, description="Floor level of the property")
    flat_top_storey: str | None = Field(
        default=None, description="Flag indicating if the flat is on the top storey"
    )
    flat_storey_count: int | None = Field(default=None, description="Number of storeys in the flat")
    main_heating_controls: int | None = Field(
        default=None, description="Main heating controls rating"
    )
    multi_glaze_proportion: int | None = Field(
        default=None, description="Proportion of multi-glazing"
    )
    glazed_type: str | None = Field(default=None, description="Type of glazing")
    glazed_area: str | None = Field(default=None, description="Glazed area type")
    extension_count: int | None = Field(default=None, description="Number of extensions")
    number_habitable_rooms: int | None = Field(
        default=None, description="Number of habitable rooms"
    )
    number_heated_rooms: int | None = Field(default=None, description="Number of heated rooms")
    low_energy_lighting: int | None = Field(
        default=None, description="Proportion of low energy lighting"
    )
    number_open_fireplaces: int | None = Field(
        default=None, description="Number of open fireplaces"
    )
    hotwater_description: str | None = Field(
        default=None, description="Description of the hot water system"
    )
    hot_water_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of the hot water system"
    )
    hot_water_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the hot water system"
    )
    floor_description: str | None = Field(default=None, description="Description of the floor")
    floor_energy_eff: str | None = Field(default=None, description="Energy efficiency of the floor")
    floor_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the floor"
    )
    windows_description: str | None = Field(default=None, description="Description of the windows")
    windows_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of the windows"
    )
    windows_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the windows"
    )
    walls_description: str | None = Field(default=None, description="Description of the walls")
    walls_energy_eff: str | None = Field(default=None, description="Energy efficiency of the walls")
    walls_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the walls"
    )
    secondheat_description: str | None = Field(
        default=None, description="Description of the secondary heating system"
    )
    sheating_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of secondary heating"
    )
    sheating_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of secondary heating"
    )
    roof_description: str | None = Field(default=None, description="Description of the roof")
    roof_energy_eff: str | None = Field(default=None, description="Energy efficiency of the roof")
    roof_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the roof"
    )
    mainheat_description: str | None = Field(
        default=None, description="Description of the main heating system"
    )
    mainheat_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of the main heating system"
    )
    mainheat_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the main heating system"
    )
    mainheatcont_description: str | None = Field(
        default=None, description="Description of main heating controls"
    )
    mainheatc_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of main heating controls"
    )
    mainheatc_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of main heating controls"
    )
    lighting_description: str | None = Field(
        default=None, description="Description of the lighting system"
    )
    lighting_energy_eff: str | None = Field(
        default=None, description="Energy efficiency of the lighting system"
    )
    lighting_env_eff: str | None = Field(
        default=None, description="Environmental efficiency of the lighting system"
    )
    main_fuel: str | None = Field(default=None, description="Main fuel type used in the property")
    wind_turbine_count: int | None = Field(default=None, description="Number of wind turbines")
    heat_loss_corridor: str | None = Field(
        default=None, description="Description of heat loss through corridors"
    )
    unheated_corridor_length: float | None = Field(
        default=None, description="Length of unheated corridors"
    )
    floor_height: float | None = Field(default=None, description="Height of the floor")
    photo_supply: float | None = Field(default=None, description="Photo supply information")
    solar_water_heating_flag: str | None = Field(
        default=None, description="Flag indicating presence of solar water heating"
    )
    mechanical_ventilation: str | None = Field(
        default=None, description="Type of mechanical ventilation"
    )
    construction_age_band: str | None = Field(
        default=None, description="Construction age band of the property"
    )
    lodgement_datetime: datetime | None = Field(default=None, description="Lodgement date and time")
    tenure: str | None = Field(default=None, description="Tenure type of the property")
    fixed_lighting_outlets_count: int | None = Field(
        default=None, description="Count of fixed lighting outlets"
    )
    low_energy_fixed_light_count: int | None = Field(
        default=None, description="Count of low energy fixed lights"
    )
