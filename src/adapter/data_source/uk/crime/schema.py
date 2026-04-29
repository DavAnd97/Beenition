import datetime
import typing as t
from enum import Enum

from loguru import logger
from pydantic import BaseModel

from src.common.time import nta_strptime_to_dt_utc
from src.domain import crime as domain_crime
from src.domain import location as domain_location


class CrimeType(Enum):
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


class StreetSchema(BaseModel):
    Crime_ID: str | None
    Month: datetime.datetime | None
    Reported_by: str | None
    Falls_within: str | None
    Longitude: float | None
    Latitude: float | None
    Location: str | None
    LSOA_code: str | None
    LSOA_name: str | None
    Crime_type: CrimeType | None
    Last_outcome_category: str | None
    Context: float | None

    @classmethod
    def parse_row(cls, row: dict) -> t.Self:
        """Parse a single row into a DataModel instance."""
        mapped_row = {
            "Crime_ID": row.get("Crime ID"),
            # 2024-09
            "Month": nta_strptime_to_dt_utc(row.get("Month"), "%Y-%m"),
            "Reported_by": row.get("Reported by"),
            "Falls_within": row.get("Falls within"),
            "Longitude": row.get("Longitude"),
            "Latitude": row.get("Latitude"),
            "Location": row.get("Location"),
            "LSOA_code": row.get("LSOA code"),
            "LSOA_name": row.get("LSOA name"),
            "Crime_type": row.get("Crime type"),
            "Last_outcome_category": row.get("Last outcome category"),
            "Context": row.get("Context"),
        }
        return cls.model_validate(mapped_row)

    @property
    def crime(self) -> domain_crime.Crime | None:
        if not self.Crime_ID:
            logger.debug("Crime ID is empty", crime=self)
            return None
        if not self.Longitude or not self.Latitude:
            logger.debug("Longitude or Latitude is empty", crime=self)
            return None
        if not self.Crime_type or not self.Crime_type.value:
            logger.debug("Crime type is empty", crime=self)
            return None
        if not self.Month:
            logger.debug("Month is empty", crime=self)
            return None
        return domain_crime.Crime(
            id=domain_crime.CrimeId.build(self.Crime_ID),
            registration_number=self.Crime_ID,
            location=domain_location.Location(
                latitude=self.Latitude,
                longitude=self.Longitude,
            ),
            crime_type=domain_crime.CrimeType(self.Crime_type.value),
            reported_at=self.Month,
        )


class Type(Enum):
    PERSON_SEARCH = "Person search"
    PERSON_AND_VEHICLE_SEARCH = "Person and Vehicle search"
    VEHICLE_SEARCH = "Vehicle search"


class PartOfAPolicingOperation(Enum):
    FALSE = "False"
    TRUE = "True"


class Gender(Enum):
    MALE = "Male"
    FEMALE = "Female"


class AgeRange(Enum):
    _10_17 = "10-17"
    OVER_34 = "over 34"
    _25_34 = "25-34"
    _18_24 = "18-24"
    UNDER_10 = "under 10"


class SelfDefinedEthnicity(Enum):
    WHITE_ENGLISH_WELSH_SCOTTISH_NORTHERN_IRISH_BRITISH = (
        "White - English/Welsh/Scottish/Northern Irish/British"
    )
    OTHER_ETHNIC_GROUP_ANY_OTHER_ETHNIC_GROUP = "Other ethnic group - Any other ethnic group"
    MIXED_MULTIPLE_ETHNIC_GROUPS_WHITE_AND_BLACK_CARIBBEAN = (
        "Mixed/Multiple ethnic groups - White and Black Caribbean"
    )
    ASIAN_ASIAN_BRITISH_PAKISTANI = "Asian/Asian British - Pakistani"
    ASIAN_ASIAN_BRITISH_ANY_OTHER_ASIAN_BACKGROUND = (
        "Asian/Asian British - Any other Asian background"
    )
    BLACK_AFRICAN_CARIBBEAN_BLACK_BRITISH_ANY_OTHER_BLACK_AFRICAN_CARIBBEAN_BACKGROUND = (
        "Black/African/Caribbean/Black British - Any other Black/African/Caribbean background"
    )
    OTHER_ETHNIC_GROUP_NOT_STATED = "Other ethnic group - Not stated"
    MIXED_MULTIPLE_ETHNIC_GROUPS_WHITE_AND_ASIAN = "Mixed/Multiple ethnic groups - White and Asian"
    BLACK_AFRICAN_CARIBBEAN_BLACK_BRITISH_AFRICAN = (
        "Black/African/Caribbean/Black British - African"
    )
    WHITE_ANY_OTHER_WHITE_BACKGROUND = "White - Any other White background"
    MIXED_MULTIPLE_ETHNIC_GROUPS_ANY_OTHER_MIXED_MULTIPLE_ETHNIC_BACKGROUND = (
        "Mixed/Multiple ethnic groups - Any other Mixed/Multiple ethnic background"
    )
    ASIAN_ASIAN_BRITISH_BANGLADESHI = "Asian/Asian British - Bangladeshi"
    BLACK_AFRICAN_CARIBBEAN_BLACK_BRITISH_CARIBBEAN = (
        "Black/African/Caribbean/Black British - Caribbean"
    )
    WHITE_IRISH = "White - Irish"
    ASIAN_ASIAN_BRITISH_INDIAN = "Asian/Asian British - Indian"
    OTHER_ETHNIC_GROUP_ARAB = "Other ethnic group - Arab"
    WHITE_GYPSY_OR_IRISH_TRAVELLER = "White - Gypsy or Irish Traveller"


class OfficerDefinedEthnicity(Enum):
    WHITE = "White"
    BLACK = "Black"
    ASIAN = "Asian"
    OTHER = "Other"


class Legislation(Enum):
    POLICE_AND_CRIMINAL_EVIDENCE_ACT_1984_SECTION_1_ = (
        "Police and Criminal Evidence Act 1984 (section 1)"
    )
    FIREARMS_ACT_1968_SECTION_47_ = "Firearms Act 1968 (section 47)"
    MISUSE_OF_DRUGS_ACT_1971_SECTION_23_ = "Misuse of Drugs Act 1971 (section 23)"
    PSYCHOACTIVE_SUBSTANCES_ACT_2016_S36_2_ = "Psychoactive Substances Act 2016 (s36(2))"


class ObjectOfSearch(Enum):
    OFFENSIVE_WEAPONS = "Offensive weapons"
    FIREARMS = "Firearms"
    CONTROLLED_DRUGS = "Controlled drugs"
    STOLEN_GOODS = "Stolen goods"
    ARTICLE_FOR_USE_IN_THEFT = "Article for use in theft"
    PSYCHOACTIVE_SUBSTANCES = "Psychoactive substances"
    ARTICLES_FOR_USE_IN_CRIMINAL_DAMAGE = "Articles for use in criminal damage"
    FIREWORKS = "Fireworks"


class Outcome(Enum):
    A_NO_FURTHER_ACTION_DISPOSAL = "A no further action disposal"
    COMMUNITY_RESOLUTION = "Community resolution"
    ARREST = "Arrest"
    SUMMONS_CHARGED_BY_POST = "Summons / charged by post"
    CAUTION_SIMPLE_OR_CONDITIONAL_ = "Caution (simple or conditional)"


class OutcomeLinkedToObjectOfSearch(Enum):
    TRUE = "True"
    FALSE = "False"


class RemovalOfMoreThanJustOuterClothing(Enum):
    FALSE = "False"
    TRUE = "True"


class StopAndSearchSchema(BaseModel):
    Type: Type | None
    Date: str | None
    Part_of_a_policing_operation: PartOfAPolicingOperation | None
    Policing_operation: float | None
    Latitude: float | None
    Longitude: float | None
    Gender: Gender | None
    Age_range: AgeRange | None
    Self_defined_ethnicity: SelfDefinedEthnicity | None
    Officer_defined_ethnicity: OfficerDefinedEthnicity | None
    Legislation: Legislation | None
    Object_of_search: ObjectOfSearch | None
    Outcome: Outcome | None
    Outcome_linked_to_object_of_search: OutcomeLinkedToObjectOfSearch | None
    Removal_of_more_than_just_outer_clothing: RemovalOfMoreThanJustOuterClothing | None

    @classmethod
    def parse_row(cls, row: dict) -> t.Self:
        """Parse a single row into a DataModel instance."""
        mapped_row = {
            "Type": row.get("Type"),
            "Date": row.get("Date"),
            "Part_of_a_policing_operation": row.get("Part of a policing operation"),
            "Policing_operation": row.get("Policing operation"),
            "Latitude": row.get("Latitude"),
            "Longitude": row.get("Longitude"),
            "Gender": row.get("Gender"),
            "Age_range": row.get("Age range"),
            "Self-defined_ethnicity": row.get("Self-defined ethnicity"),
            "Officer-defined_ethnicity": row.get("Officer-defined ethnicity"),
            "Legislation": row.get("Legislation"),
            "Object_of_search": row.get("Object of search"),
            "Outcome": row.get("Outcome"),
            "Outcome_linked_to_object_of_search": row.get("Outcome linked to object of search"),
            "Removal_of_more_than_just_outer_clothing": row.get(
                "Removal of more than just outer clothing"
            ),
        }
        return cls.model_validate(mapped_row)
