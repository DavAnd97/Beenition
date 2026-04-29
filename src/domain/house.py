import datetime
import enum
import typing as t
import uuid

import pydantic

from src.domain import base_entity
from src.domain import location as domain_location
from src.domain.file import FileId
from src.domain.location import Address, Location


class HouseType(enum.StrEnum):
    """Type of house e.g. detached, semi-detached, terraced, etc."""

    DETACHED = enum.auto()
    SEMI_DETACHED = enum.auto()
    TERRACED = enum.auto()
    FLAT = enum.auto()
    OTHER = enum.auto()


class HoldType(enum.StrEnum):
    """Type of property duration e.g. freehold, leasehold, etc."""

    FREEHOLD = enum.auto()
    LEASEHOLD = enum.auto()
    UNKNOWN = enum.auto()


class PaymentDuration(enum.StrEnum):
    """Type of payment duration e.g. monthly, yearly, etc."""

    WEEKLY = enum.auto()
    MONTHLY = enum.auto()
    YEARLY = enum.auto()
    ONE_OFF = enum.auto()


class HouseId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "house"


class House(base_entity.BaseEntity[HouseId]):
    """
    A model to represent any domicile and the status of the domicile
    e.g. freehold, leasehold, etc.
    """

    building_id: domain_location.BuildingId = pydantic.Field(
        description="Unique identifier of the building"
    )

    house_type: HouseType = pydantic.Field(
        description="Type of house e.g. detached, semi-detached, terraced, etc."
    )
    new_build: bool | None = pydantic.Field(default=None, description="If the house is a new build")

    hold_type: HoldType = pydantic.Field(
        description="Type of property duration e.g. freehold, leasehold, etc."
    )


class TransactionType(enum.StrEnum):
    """Type of transaction e.g. sale, rent, etc."""

    SALE = enum.auto()
    RENT = enum.auto()


class OnTheMarketHouseId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "on_the_market_house"


class AgentId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "agent"

    @classmethod
    def new(cls) -> t.Self:
        raise NotImplementedError(
            "AgentId.new() is not implemented for Agent."
            " Use instead AgentId.build(name: str) to create a new AgentId"
        )

    @classmethod
    def build(cls, name: str) -> t.Self:
        return cls(value=uuid.uuid5(uuid.NAMESPACE_DNS, name), prefix=cls.entity_id_prefix)


class Agent(base_entity.BaseEntity[AgentId]):
    name: str
    phone_contact: str | None
    address: Address | None
    logo: FileId | None

    def __hash__(self) -> int:
        """Hash the agent by their id."""
        return hash(str(self.id.value))

    def __eq__(self, other: object) -> bool:
        """Compare two agents by their id."""
        if not isinstance(other, Agent):
            return False
        return self.id == other.id


class OnTheMarketHouseHouseTags(pydantic.BaseModel):
    high_ceilings: bool = pydantic.Field(default=False)
    stone_flooring: bool = pydantic.Field(default=False)
    balcony: bool = pydantic.Field(default=False)
    fireplace: bool = pydantic.Field(default=False)
    open_plan_kitchen: bool = pydantic.Field(default=False)
    sash_windows: bool = pydantic.Field(default=False)
    wooden_flooring: bool = pydantic.Field(default=False)
    exposed_brickwork: bool = pydantic.Field(default=False)
    patio: bool = pydantic.Field(default=False)
    kitchen_diner: bool = pydantic.Field(default=False)
    integrated_appliances: bool = pydantic.Field(default=False)
    roof_terrace: bool = pydantic.Field(default=False)
    wooden_beams: bool = pydantic.Field(default=False)
    laminate_flooring: bool = pydantic.Field(default=False)
    wood_burning_fireplace: bool = pydantic.Field(default=False)
    lawn: bool = pydantic.Field(default=False)
    breakfast_bar: bool = pydantic.Field(default=False)
    kitchen_island: bool = pydantic.Field(default=False)
    shed: bool = pydantic.Field(default=False)
    garage: bool = pydantic.Field(default=False)
    utility_room: bool = pydantic.Field(default=False)
    home_office: bool = pydantic.Field(default=False)
    double_glazing: bool = pydantic.Field(default=False)
    solar_panels: bool = pydantic.Field(default=False)
    wine_cellar: bool = pydantic.Field(default=False)
    gym: bool = pydantic.Field(default=False)
    sauna: bool = pydantic.Field(default=False)
    air_conditioning: bool = pydantic.Field(default=False)
    garden: bool = pydantic.Field(default=False)
    terrace: bool = pydantic.Field(default=False)
    loft_conversion: bool = pydantic.Field(default=False)
    basement: bool = pydantic.Field(default=False)
    driveway: bool = pydantic.Field(default=False)
    wardrobes: bool = pydantic.Field(default=False)
    chandelier: bool = pydantic.Field(default=False)
    panoramic_windows: bool = pydantic.Field(default=False)
    skylights: bool = pydantic.Field(default=False)
    glass_partitions: bool = pydantic.Field(default=False)
    spiral_staircase: bool = pydantic.Field(default=False)
    modern_light_fixtures: bool = pydantic.Field(default=False)
    rainfall_shower: bool = pydantic.Field(default=False)
    tiled_walls: bool = pydantic.Field(default=False)
    breakfast_nook: bool = pydantic.Field(default=False)
    outdoor_seating_area: bool = pydantic.Field(default=False)
    pergola: bool = pydantic.Field(default=False)
    decking: bool = pydantic.Field(default=False)
    bar_area: bool = pydantic.Field(default=False)
    bookshelves: bool = pydantic.Field(default=False)
    wall_mounted_tv: bool = pydantic.Field(default=False)
    sliding_doors: bool = pydantic.Field(default=False)
    bi_fold_doors: bool = pydantic.Field(default=False)


class EPCRating(pydantic.BaseModel):
    current_epc_rating: int | None = pydantic.Field(
        default=None, description="Current EPC rating marked from 0-100"
    )
    potential_epc_rating: int | None = pydantic.Field(
        default=None, description="Potential EPC rating marked from 0-100"
    )


class Currency(enum.StrEnum):
    """Currency of the transaction."""

    GBP = enum.auto()


class OnTheMarketHouse(base_entity.BaseEntity[OnTheMarketHouseId]):
    house_id: HouseId | None
    address: Address
    tags: OnTheMarketHouseHouseTags | None
    epc_rating: EPCRating | None
    epc_rating_image: FileId | None
    floor_plan_image: FileId | None
    generated_description: str | None
    site_url: str
    description: str | None
    transaction_type: TransactionType
    price: float | None
    price_tbd: bool
    payment_currency: Currency
    payment_duration: PaymentDuration
    bedrooms: int | None
    bathrooms: int | None
    location: Location
    agent_id: AgentId
    hold_type: HoldType
    live: bool


class HouseTransactionId(base_entity.BaseEntityId):
    """Unique identifier of the house transaction."""

    entity_id_prefix = "house_transaction"


class HouseTransaction(base_entity.BaseEntity[HouseTransactionId]):
    """A model to represent any transaction of a house e.g. sale, rent, etc."""

    house_id: HouseId = pydantic.Field(description="Unique identifier of the house")
    transaction_type: TransactionType = pydantic.Field(
        description="Type of transaction e.g. sale, rent, etc."
    )
    currency: Currency = pydantic.Field(description="Currency of the transaction.")
    price: float = pydantic.Field(description="Price of the transaction")
    date: datetime.datetime = pydantic.Field(description="Date of the transaction")
