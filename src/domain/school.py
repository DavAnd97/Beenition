import datetime
import enum
import typing as t
import uuid

import pydantic

from src.domain import base_entity
from src.domain.location import BuildingId


class SchoolTypeGroup(enum.StrEnum):
    """Type of school e.g. primary, secondary, etc."""

    CHILDREN_S_CENTRES = "Children's Centres"
    LOCAL_AUTHORITY_MAINTAINED_SCHOOLS = "Local authority maintained schools"
    INDEPENDENT_SCHOOLS = "Independent schools"
    SPECIAL_SCHOOLS = "Special schools"
    OTHER_TYPES = "Other types"
    ACADEMIES = "Academies"
    COLLEGES = "Colleges"
    UNIVERSITIES = "Universities"
    FREE_SCHOOLS = "Free Schools"
    ONLINE_PROVIDER = "Online provider"
    WELSH_SCHOOLS = "Welsh schools"


class SchoolOpen(enum.StrEnum):
    OPEN = "Open"
    CLOSED = "Closed"
    OPEN_BUT_PROPOSED_TO_CLOSE = "Open, but proposed to close"
    PROPOSED_TO_OPEN = "Proposed to open"


class SchoolType(enum.StrEnum):
    PRIMARY = "Primary"
    NURSERY = "Nursery"
    SECONDARY = "Secondary"
    ALL_THROUGH = "All-through"
    MIDDLE_DEEMED_SECONDARY = "Middle deemed secondary"
    MIDDLE_DEEMED_PRIMARY = "Middle deemed primary"
    _16_PLUS = "16 plus"


class Boarding(enum.StrEnum):
    NO_BOARDERS = "No boarders"
    BOARDING_SCHOOL = "Boarding school"
    CHILDREN_S_HOME_BOARDING_SCHOOL_ = "Children's home (Boarding school)"
    COLLEGE_FE_RESIDENTIAL_ACCOMMODATION = "College / FE residential accommodation"


class Gender(enum.StrEnum):
    MIXED = "Mixed"
    GIRLS = "Girls"
    BOYS = "Boys"


class ReligiousEthos(enum.StrEnum):
    DOES_NOT_APPLY = "Does not apply"
    INTER_NON_DENOMINATIONAL = "Inter- / non- denominational"
    CHRISTIAN = "Christian"
    CHURCH_OF_ENGLAND = "Church of England"
    ROMAN_CATHOLIC = "Roman Catholic"
    CHURCH_OF_ENGLAND_CHRISTIAN = "Church of England/Christian"
    JEWISH = "Jewish"
    ORTHODOX_JEWISH = "Orthodox Jewish"
    MUSLIM = "Muslim"
    ANGLICAN = "Anglican"
    MULTI_FAITH = "Multi-faith"
    HINDU = "Hindu"
    METHODIST = "Methodist"
    CATHOLIC = "Catholic"
    ANGLICAN_CHURCH_OF_ENGLAND = "Anglican/Church of England"
    SEVENTH_DAY_ADVENTIST = "Seventh Day Adventist"
    UNITARIAN = "Unitarian"
    CHRISTIAN_NON_DENOMINATIONAL = "Christian/non-denominational"
    ISLAM = "Islam"
    CHARADI_JEWISH = "Charadi Jewish"
    MORAVIAN = "Moravian"
    QUAKER = "Quaker"
    CONGREGATIONAL_CHURCH = "Congregational Church"
    UNITED_REFORMED_CHURCH = "United Reformed Church"
    CHURCH_OF_ENGLAND_METHODIST = "Church of England/Methodist"
    CHURCH_OF_ENGLAND_FREE_CHURCH = "Church of England/Free Church"
    BUDDHIST = "Buddhist"
    SIKH = "Sikh"
    CHURCH_OF_ENGLAND_EVANGELICAL = "Church of England/Evangelical"
    GREEK_ORTHODOX = "Greek Orthodox"
    PLYMOUTH_BRETHREN_CHRISTIAN_CHURCH = "Plymouth Brethren Christian Church"
    CHURCH_OF_ENGLAND_ROMAN_CATHOLIC = "Church of England/Roman Catholic"
    METHODIST_CHURCH_OF_ENGLAND = "Methodist/Church of England"
    ANGLICAN_CHRISTIAN = "Anglican/Christian"
    ROMAN_CATHOLIC_CHURCH_OF_ENGLAND = "Roman Catholic/Church of England"
    REFORMED_BAPTIST = "Reformed Baptist"
    CHURCH_OF_ENGLAND_METHODIST_UNITED_REFORM_CHURCH_BAPTIST = (
        "Church of England/Methodist/United Reform Church/Baptist"
    )


class ReligiousCharacter(enum.StrEnum):
    CHURCH_OF_ENGLAND = "Church of England"
    DOES_NOT_APPLY = "Does not apply"
    ROMAN_CATHOLIC = "Roman Catholic"
    CATHOLIC = "Catholic"
    JEWISH = "Jewish"
    CHARADI_JEWISH = "Charadi Jewish"
    ISLAM = "Islam"
    CHRISTIAN = "Christian"
    ANGLICAN = "Anglican"
    ORTHODOX_JEWISH = "Orthodox Jewish"
    MUSLIM = "Muslim"
    HINDU = "Hindu"
    METHODIST = "Methodist"
    FREE_CHURCH = "Free Church"
    SEVENTH_DAY_ADVENTIST = "Seventh Day Adventist"
    CHURCH_OF_ENGLAND_CHRISTIAN = "Church of England/Christian"
    CHURCH_OF_ENGLAND_METHODIST = "Church of England/Methodist"
    CONGREGATIONAL_CHURCH = "Congregational Church"
    CHURCH_OF_ENGLAND_FREE_CHURCH = "Church of England/Free Church"
    CHRISTIAN_EVANGELICAL = "Christian/Evangelical"
    PROTESTANT_EVANGELICAL = "Protestant/Evangelical"
    CHURCH_OF_ENGLAND_ROMAN_CATHOLIC = "Church of England/Roman Catholic"
    MORAVIAN = "Moravian"
    QUAKER = "Quaker"
    UNITED_REFORMED_CHURCH = "United Reformed Church"
    MULTI_FAITH = "Multi-faith"
    ANGLICAN_EVANGELICAL = "Anglican/Evangelical"
    CHURCH_OF_ENGLAND_EVANGELICAL = "Church of England/Evangelical"
    CHRISTIAN_METHODIST = "Christian/Methodist"
    ROMAN_CATHOLIC_CHURCH_OF_ENGLAND = "Roman Catholic/Church of England"
    ANGLICAN_CHRISTIAN = "Anglican/Christian"
    ROMAN_CATHOLIC_ANGLICAN = "Roman Catholic/Anglican"
    INTER_NON_DENOMINATIONAL = "Inter- / non- denominational"
    ANGLICAN_CHURCH_OF_ENGLAND = "Anglican/Church of England"
    BUDDHIST = "Buddhist"
    CHRISTIAN_NON_DENOMINATIONAL = "Christian/non-denominational"
    PROTESTANT = "Protestant"
    CHRISTIAN_SCIENCE = "Christian Science"
    CHURCH_OF_ENGLAND_UNITED_REFORMED_CHURCH = "Church of England/United Reformed Church"
    REFORMED_BAPTIST = "Reformed Baptist"
    GREEK_ORTHODOX = "Greek Orthodox"
    CHURCH_OF_ENGLAND_METHODIST_UNITED_REFORM_CHURCH_BAPTIST = (
        "Church of England/Methodist/United Reform Church/Baptist"
    )
    PLYMOUTH_BRETHREN_CHRISTIAN_CHURCH = "Plymouth Brethren Christian Church"
    SIKH = "Sikh"
    SUNNI_DEOBANDI = "Sunni Deobandi"
    METHODIST_CHURCH_OF_ENGLAND = "Methodist/Church of England"


class SEN1(enum.StrEnum):
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"
    SPLD_SPECIFIC_LEARNING_DIFFICULTY = "SpLD - Specific Learning Difficulty"
    HI_HEARING_IMPAIRMENT = "HI - Hearing Impairment"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    VI_VISUAL_IMPAIRMENT = "VI - Visual Impairment"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    NOT_APPLICABLE = "Not Applicable"
    OTH_OTHER_DIFFICULTY_DISABILITY = "OTH - Other Difficulty/Disability"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"


class SEN2(enum.StrEnum):
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    VI_VISUAL_IMPAIRMENT = "VI - Visual Impairment"
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    HI_HEARING_IMPAIRMENT = "HI - Hearing Impairment"
    OTH_OTHER_DIFFICULTY_DISABILITY = "OTH - Other Difficulty/Disability"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    SPLD_SPECIFIC_LEARNING_DIFFICULTY = "SpLD - Specific Learning Difficulty"


class SEN3(enum.StrEnum):
    OTH_OTHER_DIFFICULTY_DISABILITY = "OTH - Other Difficulty/Disability"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"
    HI_HEARING_IMPAIRMENT = "HI - Hearing Impairment"
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    VI_VISUAL_IMPAIRMENT = "VI - Visual Impairment"


class SEN4(enum.StrEnum):
    HI_HEARING_IMPAIRMENT = "HI - Hearing Impairment"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    OTH_OTHER_DIFFICULTY_DISABILITY = "OTH - Other Difficulty/Disability"


class SEN5(enum.StrEnum):
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    HI_HEARING_IMPAIRMENT = "HI - Hearing Impairment"


class SEN6(enum.StrEnum):
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    SLCN_SPEECH_LANGUAGE_AND_COMMUNICATION = "SLCN - Speech, language and Communication"


class SEN7(enum.StrEnum):
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    ASD_AUTISTIC_SPECTRUM_DISORDER = "ASD - Autistic Spectrum Disorder"


class SEN8(enum.StrEnum):
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    SEMH_SOCIAL_EMOTIONAL_AND_MENTAL_HEALTH = "SEMH - Social, Emotional and Mental Health"


class SEN9(enum.StrEnum):
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    MSI_MULTI_SENSORY_IMPAIRMENT = "MSI - Multi-Sensory Impairment"


class SEN10(enum.StrEnum):
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    PD_PHYSICAL_DISABILITY = "PD - Physical Disability"


class SEN11(enum.StrEnum):
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"
    MLD_MODERATE_LEARNING_DIFFICULTY = "MLD - Moderate Learning Difficulty"


class SEN12(enum.StrEnum):
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )
    SLD_SEVERE_LEARNING_DIFFICULTY = "SLD - Severe Learning Difficulty"


class SEN13(enum.StrEnum):
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )


class SchoolRatingAgencyType(enum.StrEnum):
    OFSTED = "Ofsted"


class Rating(enum.StrEnum):
    OUTSTANDING = "Outstanding"
    GOOD = "Good"
    REQUIRES_IMPROVEMENT = "Requires improvement"
    SERIOUS_WEAKNESSES = "Serious Weaknesses"
    INADEQUATE = "Inadequate"
    SPECIAL_MEASURES = "Special Measures"


class SchoolId(base_entity.BaseEntityId):
    """Unique identifier of the school."""

    entity_id_prefix = "school"

    @classmethod
    def new(cls) -> t.Self:
        raise NotImplementedError(
            "SchoolId.new() is not implemented for School."
            " Use instead SchoolId.build(registration_number: str) to create a new SchoolId"
        )

    @classmethod
    def build(cls, registration_number: str) -> t.Self:
        return cls(
            value=uuid.uuid5(uuid.NAMESPACE_DNS, registration_number), prefix=cls.entity_id_prefix
        )


class School(base_entity.BaseEntity[SchoolId]):
    """School entity."""

    building_id: BuildingId = pydantic.Field(description="Building of the school.")
    name: str | None = pydantic.Field(description="Name of the school.")
    school_type_group: SchoolTypeGroup | None = pydantic.Field(description="Type of school.")
    registration_number: str | None = pydantic.Field(
        description="Registration number of the school."
    )
    school_open: SchoolOpen | None = pydantic.Field(description="Status of the school.")
    open_date: datetime.datetime | None = pydantic.Field(description="Date the school opened.")
    close_date: datetime.datetime | None = pydantic.Field(description="Date the school closed.")
    school_type: SchoolType | None = pydantic.Field(description="Type of school.")
    min_age: int | None = pydantic.Field(description="Minimum age of the school.")
    max_age: int | None = pydantic.Field(description="Maximum age of the school.")
    boarding: Boarding | None = pydantic.Field(description="Boarding status of the school.")
    has_nursery: bool | None = pydantic.Field(description="If the school has a nursery.")
    has_sixth_form: bool | None = pydantic.Field(description="If the school has a sixth form.")
    gender: Gender | None = pydantic.Field(
        description="What the mix of the gender of the school is"
    )
    religious_ethos: ReligiousEthos | None = pydantic.Field(
        description="Religious ethos of the school."
    )
    religious_character: ReligiousCharacter | None = pydantic.Field(
        description="Religious character of the school."
    )
    has_special_classes: bool | None = pydantic.Field(
        description="If the school has special classes, for special needs."
    )
    school_capacity: int | None = pydantic.Field(description="Capacity of the school.")
    number_of_pupils: int | None = pydantic.Field(description="Number of pupils in the school.")
    number_of_boys: int | None = pydantic.Field(description="Number of boys in the school.")
    number_of_girls: int | None = pydantic.Field(description="Number of girls in the school.")
    school_website: str | None = pydantic.Field(description="Website of the school.")
    telephone: str | None = pydantic.Field(description="Telephone number of the school.")
    sen1: SEN1 | None = pydantic.Field(description="Special educational needs 1.")
    sen2: SEN2 | None = pydantic.Field(description="Special educational needs 2.")
    sen3: SEN3 | None = pydantic.Field(description="Special educational needs 3.")
    sen4: SEN4 | None = pydantic.Field(description="Special educational needs 4.")
    sen5: SEN5 | None = pydantic.Field(description="Special educational needs 5.")
    sen6: SEN6 | None = pydantic.Field(description="Special educational needs 6.")
    sen7: SEN7 | None = pydantic.Field(description="Special educational needs 7.")
    sen8: SEN8 | None = pydantic.Field(description="Special educational needs 8.")
    sen9: SEN9 | None = pydantic.Field(description="Special educational needs 9.")
    sen10: SEN10 | None = pydantic.Field(description="Special educational needs 10.")
    sen11: SEN11 | None = pydantic.Field(description="Special educational needs 11.")
    sen12: SEN12 | None = pydantic.Field(description="Special educational needs 12.")
    sen13: SEN13 | None = pydantic.Field(description="Special educational needs 13.")
    school_rating_type: SchoolRatingAgencyType | None = pydantic.Field(
        description="Type of rating."
    )
    next_inspection_date: datetime.datetime | None = pydantic.Field(
        description="Date of the next inspection."
    )


class SchoolRatingId(base_entity.BaseEntityId):
    """Unique identifier of the school rating."""

    entity_id_prefix = "school_rating"


class SchoolRating(base_entity.BaseEntity[SchoolRatingId]):
    """School rating entity."""

    school_id: SchoolId = pydantic.Field(description="School being rated.")
    rating: Rating | None = pydantic.Field(description="Rating of the school.")
    date_of_inspection: datetime.datetime | None = pydantic.Field(
        description="Date of the inspection."
    )
