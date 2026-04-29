from datetime import date, datetime
from functools import cached_property

import pydantic

from src.common.time import convert_date_to_datetime
from src.domain import epc as epc_domain
from src.domain import location as location_domain
from src.domain.location import Country

COUNTRY = Country.GB


class PropertyEnergySchema(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(coerce_numbers_to_str=True)
    LMK_KEY: str | None = None
    ADDRESS1: str | None = None
    ADDRESS2: str | None = None
    ADDRESS3: str | None = None
    POSTCODE: str | None = None
    BUILDING_REFERENCE_NUMBER: int | None = None
    CURRENT_ENERGY_RATING: str | None = None
    POTENTIAL_ENERGY_RATING: str | None = None
    CURRENT_ENERGY_EFFICIENCY: int | None = None
    POTENTIAL_ENERGY_EFFICIENCY: int | None = None
    PROPERTY_TYPE: str | None = None
    BUILT_FORM: str | None = None
    INSPECTION_DATE: date | None = None
    LOCAL_AUTHORITY: str | None = None
    CONSTITUENCY: str | None = None
    COUNTY: str | None = None
    LODGEMENT_DATE: date | None = None
    TRANSACTION_TYPE: str | None = None
    ENVIRONMENT_IMPACT_CURRENT: int | None = None
    ENVIRONMENT_IMPACT_POTENTIAL: int | None = None
    ENERGY_CONSUMPTION_CURRENT: int | None = None
    ENERGY_CONSUMPTION_POTENTIAL: int | None = None
    CO2_EMISSIONS_CURRENT: float | None = None
    CO2_EMISS_CURR_PER_FLOOR_AREA: int | None = None
    CO2_EMISSIONS_POTENTIAL: float | None = None
    LIGHTING_COST_CURRENT: int | None = None
    LIGHTING_COST_POTENTIAL: int | None = None
    HEATING_COST_CURRENT: int | None = None
    HEATING_COST_POTENTIAL: int | None = None
    HOT_WATER_COST_CURRENT: int | None = None
    HOT_WATER_COST_POTENTIAL: int | None = None
    TOTAL_FLOOR_AREA: float | None = None
    ENERGY_TARIFF: str | None = None
    MAINS_GAS_FLAG: str | None = None
    FLOOR_LEVEL: str | None = None
    FLAT_TOP_STOREY: str | None = None
    FLAT_STOREY_COUNT: int | None = None
    MAIN_HEATING_CONTROLS: int | None = None
    MULTI_GLAZE_PROPORTION: int | None = None
    GLAZED_TYPE: str | None = None
    GLAZED_AREA: str | None = None
    EXTENSION_COUNT: int | None = None
    NUMBER_HABITABLE_ROOMS: int | None = None
    NUMBER_HEATED_ROOMS: int | None = None
    LOW_ENERGY_LIGHTING: int | None = None
    NUMBER_OPEN_FIREPLACES: int | None = None
    HOTWATER_DESCRIPTION: str | None = None
    HOT_WATER_ENERGY_EFF: str | None = None
    HOT_WATER_ENV_EFF: str | None = None
    FLOOR_DESCRIPTION: str | None = None
    FLOOR_ENERGY_EFF: str | None = None
    FLOOR_ENV_EFF: str | None = None
    WINDOWS_DESCRIPTION: str | None = None
    WINDOWS_ENERGY_EFF: str | None = None
    WINDOWS_ENV_EFF: str | None = None
    WALLS_DESCRIPTION: str | None = None
    WALLS_ENERGY_EFF: str | None = None
    WALLS_ENV_EFF: str | None = None
    SECONDHEAT_DESCRIPTION: str | None = None
    SHEATING_ENERGY_EFF: str | None = None
    SHEATING_ENV_EFF: str | None = None
    ROOF_DESCRIPTION: str | None = None
    ROOF_ENERGY_EFF: str | None = None
    ROOF_ENV_EFF: str | None = None
    MAINHEAT_DESCRIPTION: str | None = None
    MAINHEAT_ENERGY_EFF: str | None = None
    MAINHEAT_ENV_EFF: str | None = None
    MAINHEATCONT_DESCRIPTION: str | None = None
    MAINHEATC_ENERGY_EFF: str | None = None
    MAINHEATC_ENV_EFF: str | None = None
    LIGHTING_DESCRIPTION: str | None = None
    LIGHTING_ENERGY_EFF: str | None = None
    LIGHTING_ENV_EFF: str | None = None
    MAIN_FUEL: str | None = None
    WIND_TURBINE_COUNT: int | None = None
    HEAT_LOSS_CORRIDOR: str | None = None
    UNHEATED_CORRIDOR_LENGTH: float | None = None
    FLOOR_HEIGHT: float | None = None
    PHOTO_SUPPLY: float | None = None
    SOLAR_WATER_HEATING_FLAG: str | None = None
    MECHANICAL_VENTILATION: str | None = None
    ADDRESS: str | None = None
    LOCAL_AUTHORITY_LABEL: str | None = None
    CONSTITUENCY_LABEL: str | None = None
    POSTTOWN: str | None = None
    CONSTRUCTION_AGE_BAND: str | None = None
    LODGEMENT_DATETIME: datetime | None = None
    TENURE: str | None = None
    FIXED_LIGHTING_OUTLETS_COUNT: int | None = None
    LOW_ENERGY_FIXED_LIGHT_COUNT: int | None = None
    UPRN: int | None = None
    UPRN_SOURCE: str | None = None

    @pydantic.field_validator("MAIN_HEATING_CONTROLS", mode="before")
    @classmethod
    def validate_main_heating_controls(cls, v: str | None) -> int | None:
        if v == "%%MAINHEATCONTROL%%" or v is None:
            return None
        return int(v)


class ImprovementSchema(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(coerce_numbers_to_str=True)
    LMK_KEY: str | None = None
    IMPROVEMENT_ITEM: int | None = None
    IMPROVEMENT_SUMMARY_TEXT: str | None = None
    IMPROVEMENT_DESCR_TEXT: str | None = None
    IMPROVEMENT_ID: int | None = None
    IMPROVEMENT_ID_TEXT: str | None = None
    INDICATIVE_COST: str | None = None


class EPCSchema(pydantic.BaseModel):
    epc_property: PropertyEnergySchema
    epc_improvements: list[ImprovementSchema]

    @cached_property
    def building(self) -> location_domain.Building | None:
        if self.epc_property.UPRN:
            registration_number = str(int(float(self.epc_property.UPRN)))

            return location_domain.Building(
                id=location_domain.BuildingId.build(registration_number),
                registration_number=registration_number,
                address=location_domain.Address(
                    street=self.epc_property.ADDRESS1,
                    town_city=self.epc_property.POSTTOWN,
                    postcode=self.epc_property.POSTCODE,
                    country=COUNTRY,
                    county=self.epc_property.COUNTY,
                ),
            )
        return None

    @cached_property
    def epc(self) -> epc_domain.Epc | None:
        if self.building:
            return epc_domain.Epc(
                id=epc_domain.EpcId.new(),
                building_id=self.building.id,
                current_energy_rating=self.epc_property.CURRENT_ENERGY_RATING,
                potential_energy_rating=self.epc_property.POTENTIAL_ENERGY_RATING,
                current_energy_efficiency=self.epc_property.CURRENT_ENERGY_EFFICIENCY,
                potential_energy_efficiency=self.epc_property.POTENTIAL_ENERGY_EFFICIENCY,
                property_type=self.epc_property.PROPERTY_TYPE,
                built_form=self.epc_property.BUILT_FORM,
                inspection_date=convert_date_to_datetime(self.epc_property.INSPECTION_DATE),
                local_authority=self.epc_property.LOCAL_AUTHORITY,
                constituency=self.epc_property.CONSTITUENCY,
                county=self.epc_property.COUNTY,
                lodgement_date=convert_date_to_datetime(self.epc_property.LODGEMENT_DATE),
                transaction_type=self.epc_property.TRANSACTION_TYPE,
                environment_impact_current=self.epc_property.ENVIRONMENT_IMPACT_CURRENT,
                environment_impact_potential=self.epc_property.ENVIRONMENT_IMPACT_POTENTIAL,
                energy_consumption_current=self.epc_property.ENERGY_CONSUMPTION_CURRENT,
                energy_consumption_potential=self.epc_property.ENERGY_CONSUMPTION_POTENTIAL,
                co2_emissions_current=self.epc_property.CO2_EMISSIONS_CURRENT,
                co2_emiss_curr_per_floor_area=self.epc_property.CO2_EMISS_CURR_PER_FLOOR_AREA,
                co2_emissions_potential=self.epc_property.CO2_EMISSIONS_POTENTIAL,
                lighting_cost_current=self.epc_property.LIGHTING_COST_CURRENT,
                lighting_cost_potential=self.epc_property.LIGHTING_COST_POTENTIAL,
                heating_cost_current=self.epc_property.HEATING_COST_CURRENT,
                heating_cost_potential=self.epc_property.HEATING_COST_POTENTIAL,
                hot_water_cost_current=self.epc_property.HOT_WATER_COST_CURRENT,
                hot_water_cost_potential=self.epc_property.HOT_WATER_COST_POTENTIAL,
                total_floor_area=self.epc_property.TOTAL_FLOOR_AREA,
                energy_tariff=self.epc_property.ENERGY_TARIFF,
                mains_gas_flag=self.epc_property.MAINS_GAS_FLAG,
                floor_level=self.epc_property.FLOOR_LEVEL,
                flat_top_storey=self.epc_property.FLAT_TOP_STOREY,
                flat_storey_count=self.epc_property.FLAT_STOREY_COUNT,
                main_heating_controls=self.epc_property.MAIN_HEATING_CONTROLS,
                multi_glaze_proportion=self.epc_property.MULTI_GLAZE_PROPORTION,
                glazed_type=self.epc_property.GLAZED_TYPE,
                glazed_area=self.epc_property.GLAZED_AREA,
                extension_count=self.epc_property.EXTENSION_COUNT,
                number_habitable_rooms=self.epc_property.NUMBER_HABITABLE_ROOMS,
                number_heated_rooms=self.epc_property.NUMBER_HEATED_ROOMS,
                low_energy_lighting=self.epc_property.LOW_ENERGY_LIGHTING,
                number_open_fireplaces=self.epc_property.NUMBER_OPEN_FIREPLACES,
                hotwater_description=self.epc_property.HOTWATER_DESCRIPTION,
                hot_water_energy_eff=self.epc_property.HOT_WATER_ENERGY_EFF,
                hot_water_env_eff=self.epc_property.HOT_WATER_ENV_EFF,
                floor_description=self.epc_property.FLOOR_DESCRIPTION,
                floor_energy_eff=self.epc_property.FLOOR_ENERGY_EFF,
                floor_env_eff=self.epc_property.FLOOR_ENV_EFF,
                windows_description=self.epc_property.WINDOWS_DESCRIPTION,
                windows_energy_eff=self.epc_property.WINDOWS_ENERGY_EFF,
                windows_env_eff=self.epc_property.WINDOWS_ENV_EFF,
                walls_description=self.epc_property.WALLS_DESCRIPTION,
                walls_energy_eff=self.epc_property.WALLS_ENERGY_EFF,
                walls_env_eff=self.epc_property.WALLS_ENV_EFF,
                secondheat_description=self.epc_property.SECONDHEAT_DESCRIPTION,
                sheating_energy_eff=self.epc_property.SHEATING_ENERGY_EFF,
                sheating_env_eff=self.epc_property.SHEATING_ENV_EFF,
                roof_description=self.epc_property.ROOF_DESCRIPTION,
                roof_energy_eff=self.epc_property.ROOF_ENERGY_EFF,
                roof_env_eff=self.epc_property.ROOF_ENV_EFF,
                mainheat_description=self.epc_property.MAINHEAT_DESCRIPTION,
                mainheat_energy_eff=self.epc_property.MAINHEAT_ENERGY_EFF,
                mainheat_env_eff=self.epc_property.MAINHEAT_ENV_EFF,
                mainheatcont_description=self.epc_property.MAINHEATCONT_DESCRIPTION,
                mainheatc_energy_eff=self.epc_property.MAINHEATC_ENERGY_EFF,
                mainheatc_env_eff=self.epc_property.MAINHEATC_ENV_EFF,
                lighting_description=self.epc_property.LIGHTING_DESCRIPTION,
                lighting_energy_eff=self.epc_property.LIGHTING_ENERGY_EFF,
                lighting_env_eff=self.epc_property.LIGHTING_ENV_EFF,
                main_fuel=self.epc_property.MAIN_FUEL,
                wind_turbine_count=self.epc_property.WIND_TURBINE_COUNT,
                heat_loss_corridor=self.epc_property.HEAT_LOSS_CORRIDOR,
                unheated_corridor_length=self.epc_property.UNHEATED_CORRIDOR_LENGTH,
                floor_height=self.epc_property.FLOOR_HEIGHT,
                photo_supply=self.epc_property.PHOTO_SUPPLY,
                solar_water_heating_flag=self.epc_property.SOLAR_WATER_HEATING_FLAG,
                mechanical_ventilation=self.epc_property.MECHANICAL_VENTILATION,
                construction_age_band=self.epc_property.CONSTRUCTION_AGE_BAND,
                lodgement_datetime=self.epc_property.LODGEMENT_DATETIME,
                tenure=self.epc_property.TENURE,
                fixed_lighting_outlets_count=self.epc_property.FIXED_LIGHTING_OUTLETS_COUNT,
                low_energy_fixed_light_count=self.epc_property.LOW_ENERGY_FIXED_LIGHT_COUNT,
            )
        return None
