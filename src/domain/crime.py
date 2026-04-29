import datetime
import enum
import typing as t
import uuid

from src.domain import base_entity
from src.domain import location as domain_location


class CrimeType(enum.StrEnum):
    DRUGS = "Drugs"
    OTHER_CRIME = "Other crime"
    ANTI_SOCIAL_BEHAVIOUR = "Anti-social behaviour"
    VIOLENCE_AND_SEXUAL_OFFENCES = "Violence and sexual offences"
    OTHER_THEFT = "Other theft"
    PUBLIC_ORDER = "Public order"
    CRIMINAL_DAMAGE_AND_ARSON = "Criminal damage and arson"
    VEHICLE_CRIME = "Vehicle crime"
    SHOPLIFTING = "Shoplifting"
    BURGLARY = "Burglary"
    ROBBERY = "Robbery"
    POSSESSION_OF_WEAPONS = "Possession of weapons"
    BICYCLE_THEFT = "Bicycle theft"
    THEFT_FROM_THE_PERSON = "Theft from the person"


class CrimeId(base_entity.BaseEntityId):
    """Unique identifier of the house."""

    entity_id_prefix = "crime"

    @classmethod
    def new(cls) -> t.Self:
        raise NotImplementedError(
            "Crime.new() is not implemented for Crime."
            " Use instead Crime.build(registration_number: str) to create a new CrimeId"
        )

    @classmethod
    def build(cls, registration_number: str) -> t.Self:
        return cls(
            value=uuid.uuid5(uuid.NAMESPACE_DNS, registration_number), prefix=cls.entity_id_prefix
        )


class Crime(base_entity.BaseEntity[CrimeId]):
    location: domain_location.Location
    crime_type: CrimeType
    reported_at: datetime.datetime
    registration_number: str
