import datetime
from datetime import date
from enum import Enum
from functools import cached_property

import pydantic
from loguru import logger

from src.domain import house as domain_house
from src.domain import location as domain_location
from src.domain.location import Country

COUNTRY = Country.GB


class PropertyType(str, Enum):
    DETACHED = "D"
    SEMI_DETACHED = "S"
    TERRACED = "T"
    FLAT = "F"
    OTHER = "O"


class OldNewType(str, Enum):
    NEW = "Y"
    ESTABLISHED = "N"


class DurationType(str, Enum):
    FREEHOLD = "F"
    LEASEHOLD = "L"
    UNKNOWN = "U"


class PPDCatType(str, Enum):
    STANDARD = "A"
    ADDITIONAL = "B"


class RecordStatus(str, Enum):
    ADDITION = "A"
    CHANGE = "C"
    DELETE = "D"


class PricePaidData(pydantic.BaseModel):
    transaction_unique_identifier: str | None = pydantic.Field(
        None, description="A unique reference number generated for each published sale."
    )
    price: int | None = pydantic.Field(None, description="Sale price stated on the transfer deed.")
    date_of_transfer: date | None = pydantic.Field(
        None, description="Date when the sale was completed, as stated on the transfer deed."
    )
    postcode: str | None = pydantic.Field(
        None,
        description=(
            "Postcode used at the time of the original transaction. "
            "Note that postcodes can be reallocated, and these changes are not reflected"
            " in the Price Paid Dataset."
        ),
    )
    property_type: PropertyType | None = pydantic.Field(
        None,
        description=(
            "Type of property: "
            "   D = Detached,"
            "   S = Semi-Detached,"
            "   T = Terraced,"
            "   F = Flats/Maisonettes,"
            "   O = Other. "
            "Note: - End-of-terrace properties are included in the Terraced category. "
            "- 'Other' is valid where the transaction relates to a property type"
            " not covered by existing values."
        ),
    )
    old_new: OldNewType | None = pydantic.Field(
        None, description="Y = a newly built property, N = an established residential building."
    )
    duration: DurationType | None = pydantic.Field(
        None,
        description=(
            "Relates to the tenure: F = Freehold, L = Leasehold, etc. "
            "Note that HM Land Registry does not record leases of 7 years or less"
            " in the Price Paid Dataset."
        ),
    )
    paon: str | None = pydantic.Field(
        None, description="Primary Addressable Object Name, typically the house number or name."
    )
    saon: str | None = pydantic.Field(
        None,
        description=(
            "Secondary Addressable Object Name."
            "Where a property has been divided into separate units (for example, flats), "
            "the PAON identifies the building, and a SAON specifies the separate unit/flat."
        ),
    )
    street: str | None = pydantic.Field(None, description="Street name.")
    locality: str | None = pydantic.Field(None, description="Locality.")
    town_city: str | None = pydantic.Field(None, description="Town or city.")
    district: str | None = pydantic.Field(None, description="District.")
    county: str | None = pydantic.Field(None, description="County.")
    ppd_category_type: PPDCatType | None = pydantic.Field(
        None,
        description=(
            "Indicates the type of Price Paid transaction: A = Standard Price Paid entry, "
            "B = Additional Price Paid entry, including repossessions, buy-to-lets, etc."
        ),
    )
    record_status: RecordStatus | None = pydantic.Field(
        None,
        description=(
            "Indicates additions, changes, and deletions to the records"
            " (applies to the monthly file only): "
            "A = Addition, C = Change, D = Delete."
        ),
    )


class PricePaidDataUPRN(PricePaidData):
    uprn: str

    @cached_property
    def building(self) -> domain_location.Building:
        return domain_location.Building(
            id=domain_location.BuildingId.build(self.uprn),
            registration_number=str(self.uprn),
            address=domain_location.Address(
                house_number=self.paon,
                street=self.street,
                town_city=self.town_city,
                postcode=self.postcode,
                country=COUNTRY,
                county=self.county,
            ),
        )

    @cached_property
    def house_domain(self) -> domain_house.House:
        if self.postcode is None:
            raise ValueError("Postcode is missing")

        match self.property_type:
            case PropertyType.DETACHED:
                house_type = domain_house.HouseType.DETACHED
            case PropertyType.SEMI_DETACHED:
                house_type = domain_house.HouseType.SEMI_DETACHED
            case PropertyType.TERRACED:
                house_type = domain_house.HouseType.TERRACED
            case PropertyType.FLAT:
                house_type = domain_house.HouseType.FLAT
            case PropertyType.OTHER:
                house_type = domain_house.HouseType.OTHER
            case _:
                logger.warning(f"Unknown property type: {self.property_type}")
                house_type = domain_house.HouseType.OTHER

        match self.duration:
            case DurationType.FREEHOLD:
                duration_type = domain_house.HoldType.FREEHOLD
            case DurationType.LEASEHOLD:
                duration_type = domain_house.HoldType.LEASEHOLD
            case DurationType.UNKNOWN:
                duration_type = domain_house.HoldType.UNKNOWN
            case _:
                logger.error(f"Unknown duration type: {self.duration}")
                msg = f"Unknown duration type: {self.duration}"
                raise ValueError(msg)

        return domain_house.House(
            id=domain_house.HouseId.new(),
            building_id=self.building.id,
            house_type=house_type,
            new_build=self.old_new == OldNewType.NEW,
            hold_type=duration_type,
        )

    def to_house_transaction_domain(self) -> domain_house.HouseTransaction:
        house = self.house_domain
        transaction_type = domain_house.TransactionType.SALE
        currency = domain_house.Currency.GBP

        if self.price is None:
            logger.error("Price is missing from transaction data", transaction=self)
            raise ValueError("Price is missing")

        if self.date_of_transfer is None:
            logger.error("Date of transfer is missing from transaction data", transaction=self)
            raise ValueError("Date of transfer is missing")

        # Convert date to datetime to dateime
        date = datetime.datetime.combine(self.date_of_transfer, datetime.datetime.min.time())

        return domain_house.HouseTransaction(
            id=domain_house.HouseTransactionId.new(),
            house_id=house.id,
            price=self.price,
            transaction_type=transaction_type,
            currency=currency,
            date=date,
        )
