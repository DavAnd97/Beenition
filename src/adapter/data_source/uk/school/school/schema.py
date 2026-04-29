import enum
import typing as t
from datetime import datetime
from functools import cached_property

from bng_latlon import OSGB36toWGS84
from loguru import logger
from pydantic import BaseModel, ConfigDict

from src.common.time import nta_strptime_to_dt_utc
from src.domain import location as domain_location
from src.domain import school as domain_school
from src.domain.location import Country

COUNTRY = Country.GB


class EstablishmentTypeGroup(enum.StrEnum):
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


class EstablishmentStatus(enum.StrEnum):
    OPEN = "Open"
    CLOSED = "Closed"
    OPEN_BUT_PROPOSED_TO_CLOSE = "Open, but proposed to close"
    PROPOSED_TO_OPEN = "Proposed to open"


class ReasonEstablishmentOpened(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    RESULT_OF_AMALGAMATION = "Result of Amalgamation"
    RESULT_OF_CLOSURE = "Result of Closure"
    NOT_RECORDED = "Not Recorded"
    NEW_PROVISION = "New Provision"
    FRESH_START = "Fresh Start"
    CHANGE_IN_STATUS = "Change in status"
    NEW_NURSERY_SCHOOL = "New Nursery School"
    CHANGE_RELIGIOUS_CHARACTER = "Change Religious Character"
    FORMER_INDEPENDENT = "Former Independent"
    ACADEMY_CONVERTER = "Academy Converter"
    ACADEMY_FREE_SCHOOL = "Academy Free School"
    FREE_SPECIAL_SCHOOL = "Free Special School"
    SPLIT_SCHOOL = "Split school"
    MEETS_ACCREDITATION_STANDARDS = "Meets accreditation standards"


class ReasonEstablishmentClosed(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    RESULT_OF_AMALGAMATION_MERGER = "Result of Amalgamation/Merger"
    CLOSURE = "Closure"
    CLOSE_NURSERY_SCHOOL = "Close Nursery School"
    ACADEMY_CONVERTER = "Academy Converter"
    FRESH_START = "Fresh Start"
    FOR_ACADEMY = "For Academy"
    DOES_NOT_MEET_CRITERIA_FOR_REGISTRATION = "Does not meet criteria for registration"
    ACADEMY_FREE_SCHOOL = "Academy Free School"
    CHANGE_RELIGIOUS_CHARACTER = "Change Religious Character"
    CHANGE_IN_STATUS = "Change in status"
    DE_REGISTERED = "De-registered"
    TRANSFERRED_TO_NEW_SPONSOR = "Transferred to new sponsor"
    CREATED_IN_ERROR_APPLICATION_REJECTED = "Created in Error - application rejected"


class PhaseOfEducation(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    PRIMARY = "Primary"
    NURSERY = "Nursery"
    SECONDARY = "Secondary"
    ALL_THROUGH = "All-through"
    MIDDLE_DEEMED_SECONDARY = "Middle deemed secondary"
    MIDDLE_DEEMED_PRIMARY = "Middle deemed primary"
    _16_PLUS = "16 plus"


class Boarders(enum.StrEnum):
    NO_BOARDERS = "No boarders"
    BOARDING_SCHOOL = "Boarding school"
    NOT_APPLICABLE = "Not applicable"
    CHILDREN_S_HOME_BOARDING_SCHOOL_ = "Children's home (Boarding school)"
    COLLEGE_FE_RESIDENTIAL_ACCOMMODATION = "College / FE residential accommodation"


class NurseryProvision(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    HAS_NURSERY_CLASSES = "Has Nursery Classes"
    NO_NURSERY_CLASSES = "No Nursery Classes"


class OfficialSixthForm(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    DOES_NOT_HAVE_A_SIXTH_FORM = "Does not have a sixth form"
    HAS_A_SIXTH_FORM = "Has a sixth form"


class Gender(enum.StrEnum):
    MIXED = "Mixed"
    GIRLS = "Girls"
    BOYS = "Boys"
    NOT_APPLICABLE = "Not applicable"


class AdmissionsPolicy(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    SELECTIVE = "Selective"
    NON_SELECTIVE = "Non-selective"


class SpecialClasses(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    NO_SPECIAL_CLASSES = "No Special Classes"
    HAS_SPECIAL_CLASSES = "Has Special Classes"


class TrustSchoolFlag(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    NOT_SUPPORTED_BY_A_TRUST = "Not supported by a trust"
    SUPPORTED_BY_A_TRUST = "Supported by a trust"
    SUPPORTED_BY_A_SINGLE_ACADEMY_TRUST = "Supported by a single-academy trust"
    SUPPORTED_BY_A_MULTI_ACADEMY_TRUST = "Supported by a multi-academy trust"


class SchoolSponsorFlag(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    LINKED_TO_A_SPONSOR = "Linked to a sponsor"
    _ = "-"


class FederationFlag(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    NOT_UNDER_A_FEDERATION = "Not under a federation"
    SUPPORTED_BY_A_FEDERATION = "Supported by a federation"


class FurtherEducationType(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    SPECIALIST_DESIGNATED_COLLEGE = "Specialist Designated College"
    GENERAL_FURTHER_EDUCATION_COLLEGE = "General Further Education College"
    SIXTH_FORM_COLLEGE_VOLUNTARY_AIDED_ = "Sixth Form College (Voluntary Aided)"
    SIXTH_FORM_COLLEGE_GENERAL_ = "Sixth Form College (General)"
    TERTIARY_COLLEGE = "Tertiary College"
    LAND_BASED_COLLEGE = "Land-Based College"
    SIXTH_FORM_COLLEGE_VOLUNTARY_CONTROLLED_ = "Sixth Form College (Voluntary Controlled)"
    ART_DESIGN_AND_PERFORMING_ARTS_COLLEGE = "Art, Design and Performing Arts College"


class BSOInspectorateName(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    EDUCATION_DEVELOPMENT_TRUST = "Education Development Trust"
    INDEPENDENT_SCHOOLS_INSPECTORATE = "Independent Schools Inspectorate"
    PENTA_INTERNATIONAL = "Penta International"
    CAMBRIDGE_EDUCATION = "Cambridge Education"


class TeenMoth(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    DOES_NOT_PROVIDE_PLACES_FOR_TEEN_MOTHERS = "Does not provide places for Teen Mothers"
    PROVIDES_PLACES_FOR_TEEN_MOTHERS = "Provides places for Teen Mothers"


class CCF(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    DOES_NOT_HAVE_CHILD_CARE_FACILITIES = "Does not have child care facilities"
    HAS_CHILD_CARE_FACILITIES = "Has child care facilities"


class SENPRU(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    PRU_DOES_HAVE_PROVISION_FOR_SEN = "PRU Does have Provision for SEN"
    PRU_DOES_NOT_HAVE_PROVISION_FOR_SEN = "PRU Does not have Provision for SEN"


class EBD(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    PRU_DOES_HAVE_EBD_PROVISION = "PRU Does have EBD provision"
    PRU_DOES_NOT_HAVE_EBD_PROVISION = "PRU Does not have EBD provision"


class FTProv(enum.StrEnum):
    PRU_OFFERS_FULL_TIME_PROVISION = "PRU offers full time provision"
    NOT_APPLICABLE = "Not applicable"
    DOES_NOT_OFFER_FULL_TIME_PROVISION = "Does not offer full time provision"


class EdByOther(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    DOES_NOT_OFFER_TUITION_BY_ANOTHER_PROVIDER = "Does not offer tuition by another provider"
    PRU_DOES_OFFER_TUITION_BY_ANOTHER_PROVIDER = "PRU does offer tuition by another provider"


class Section41Approved(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    NOT_APPROVED = "Not approved"
    APPROVED = "Approved"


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
    NONE = "None"
    PMLD_PROFOUND_AND_MULTIPLE_LEARNING_DIFFICULTY = (
        "PMLD - Profound and Multiple Learning Difficulty"
    )


class TypeOfResourcedProvision(enum.StrEnum):
    RESOURCED_PROVISION = "Resourced provision"
    SEN_UNIT = "SEN unit"
    NOT_APPLICABLE = "Not applicable"
    RESOURCED_PROVISION_AND_SEN_UNIT = "Resourced provision and SEN unit"


class GOR(enum.StrEnum):
    EAST_OF_ENGLAND = "East of England"
    NORTH_WEST = "North West"
    SOUTH_EAST = "South East"
    LONDON = "London"
    EAST_MIDLANDS = "East Midlands"
    YORKSHIRE_AND_THE_HUMBER = "Yorkshire and the Humber"
    SOUTH_WEST = "South West"
    NORTH_EAST = "North East"
    WEST_MIDLANDS = "West Midlands"
    NOT_APPLICABLE = "Not Applicable"
    WALES_PSEUDO_ = "Wales (pseudo)"


class UrbanRural(enum.StrEnum):
    _ENGLAND_WALES_RURAL_TOWN_AND_FRINGE = "(England/Wales) Rural town and fringe"
    _ENGLAND_WALES_URBAN_CITY_AND_TOWN = "(England/Wales) Urban city and town"
    _ENGLAND_WALES_URBAN_MAJOR_CONURBATION = "(England/Wales) Urban major conurbation"
    _ENGLAND_WALES_URBAN_MINOR_CONURBATION = "(England/Wales) Urban minor conurbation"
    _ENGLAND_WALES_URBAN_CITY_AND_TOWN_IN_A_SPARSE_SETTING = (
        "(England/Wales) Urban city and town in a sparse setting"
    )
    _ENGLAND_WALES_RURAL_TOWN_AND_FRINGE_IN_A_SPARSE_SETTING = (
        "(England/Wales) Rural town and fringe in a sparse setting"
    )
    _ENGLAND_WALES_RURAL_VILLAGE = "(England/Wales) Rural village"
    _ENGLAND_WALES_RURAL_HAMLET_AND_ISOLATED_DWELLINGS = (
        "(England/Wales) Rural hamlet and isolated dwellings"
    )
    _ENGLAND_WALES_RURAL_VILLAGE_IN_A_SPARSE_SETTING = (
        "(England/Wales) Rural village in a sparse setting"
    )
    _ENGLAND_WALES_RURAL_HAMLET_AND_ISOLATED_DWELLINGS_IN_A_SPARSE_SETTING = (
        "(England/Wales) Rural hamlet and isolated dwellings in a sparse setting"
    )
    _PSEUDO_CHANNEL_ISLANDS_ISLE_OF_MAN = "(pseudo) Channel Islands/Isle of Man"
    _SCOTLAND_OTHER_URBAN_AREA = "(Scotland) Other Urban Area"
    _SCOTLAND_REMOTE_SMALL_TOWN = "(Scotland) Remote Small Town"
    _SCOTLAND_ACCESSIBLE_RURAL = "(Scotland) Accessible Rural"
    _SCOTLAND_LARGE_URBAN_AREA = "(Scotland) Large Urban Area"
    _SCOTLAND_REMOTE_RURAL = "(Scotland) Remote Rural"


class InspectorateName(enum.StrEnum):
    ISI = "ISI"
    OFSTED = "Ofsted"
    BRIDGE_SCHOOLS_INSPECTORATE = "Bridge Schools' Inspectorate"
    SIS = "SIS"
    NOT_APPLICABLE = "Not applicable"


class OfstedRating(enum.StrEnum):
    OUTSTANDING = "Outstanding"
    GOOD = "Good"
    REQUIRES_IMPROVEMENT = "Requires improvement"
    SERIOUS_WEAKNESSES = "Serious Weaknesses"
    INADEQUATE = "Inadequate"
    SPECIAL_MEASURES = "Special Measures"
    INSUFFICIENT_EVIDENCE = "Insufficient evidence"


class SiteName(enum.StrEnum):
    MOTORVATIONS_HOPEWELL = "motorvations@hopewell"
    OLD_KINGDOM_HALL = "Old Kingdom Hall"
    CLUBHOUSE_UNIT_BEHIND_BENTINCK_WELFARE = "Clubhouse Unit, behind Bentinck Welfare"


class QABName(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    OFSTED = "Ofsted"


class EstablishmentAccredited(enum.StrEnum):
    NOT_APPLICABLE = "Not applicable"
    YES = "Yes"


class ReligiousEthos(enum.StrEnum):
    NONE = "None"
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


class ReligionCharacter(enum.StrEnum):
    NONE = "None"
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


class SchoolSchema(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)
    URN: str
    LA_code: str | None
    LA: str | None
    EstablishmentNumber: str | None
    EstablishmentName: str | None
    TypeOfEstablishment: str | None
    EstablishmentTypeGroup: EstablishmentTypeGroup | None
    EstablishmentStatus: EstablishmentStatus | None
    ReasonEstablishmentOpened: ReasonEstablishmentOpened | None
    OpenDate: datetime | None
    ReasonEstablishmentClosed: ReasonEstablishmentClosed | None
    CloseDate: datetime | None
    PhaseOfEducation: PhaseOfEducation | None
    StatutoryLowAge: int | None
    StatutoryHighAge: int | None
    Boarders: Boarders | None
    NurseryProvision: NurseryProvision | None
    OfficialSixthForm: OfficialSixthForm | None
    Gender: Gender | None
    ReligiousCharacter: ReligionCharacter | None
    ReligiousEthos: ReligiousEthos | None
    Diocese: str | None
    AdmissionsPolicy: AdmissionsPolicy | None
    SchoolCapacity: int | None
    SpecialClasses: SpecialClasses | None
    CensusDate: datetime | None
    NumberOfPupils: int | None
    NumberOfBoys: int | None
    NumberOfGirls: int | None
    PercentageFSM: float | None
    TrustSchoolFlag: TrustSchoolFlag | None
    Trusts: str | None
    SchoolSponsorFlag: SchoolSponsorFlag | None
    SchoolSponsors: str | None
    FederationFlag: FederationFlag | None
    Federations: str | None
    UKPRN: str | None
    FEHEIdentifier: str | None
    FurtherEducationType: FurtherEducationType | None
    OfstedLastInsp: datetime | None
    LastChangedDate: datetime | None
    Street: str | None
    Locality: str | None
    Address3: str | None
    Town: str | None
    County: str | None
    Postcode: str | None
    SchoolWebsite: str | None
    TelephoneNum: str | None
    HeadTitle: str | None
    HeadFirstName: str | None
    HeadLastName: str | None
    HeadPreferredJobTitle: str | None
    BSOInspectorateName: BSOInspectorateName | None
    InspectorateReport: str | None
    DateOfLastInspectionVisit: datetime | None
    NextInspectionVisit: datetime | None
    TeenMoth: TeenMoth | None
    TeenMothPlaces: datetime | None
    CCF: CCF | None
    SENPRU: SENPRU | None
    EBD: EBD | None
    PlacesPRU: datetime | None
    FTProv: FTProv | None
    EdByOther: EdByOther | None
    Section41Approved: Section41Approved | None
    SEN1: SEN1 | None
    SEN2: SEN2 | None
    SEN3: SEN3 | None
    SEN4: SEN4 | None
    SEN5: SEN5 | None
    SEN6: SEN6 | None
    SEN7: SEN7 | None
    SEN8: SEN8 | None
    SEN9: SEN9 | None
    SEN10: SEN10 | None
    SEN11: SEN11 | None
    SEN12: SEN12 | None
    SEN13: SEN13 | None
    TypeOfResourcedProvision: TypeOfResourcedProvision | None
    ResourcedProvisionOnRoll: datetime | None
    ResourcedProvisionCapacity: datetime | None
    SenUnitOnRoll: datetime | None
    SenUnitCapacity: datetime | None
    GOR: GOR | None
    DistrictAdministrative: str | None
    AdministrativeWard: str | None
    ParliamentaryConstituency: str | None
    UrbanRural: UrbanRural | None
    GSSLACode: str | None
    Easting: float | None
    Northing: float | None
    MSOA: str | None
    LSOA: str | None
    InspectorateName: InspectorateName | None
    SENStat: datetime | None
    SENNoStat: datetime | None
    PropsName: str | None
    OfstedRating: OfstedRating | None
    Country: str | None
    UPRN: str | None
    SiteName: SiteName | None
    QABName: QABName | None
    EstablishmentAccredited: EstablishmentAccredited | None
    QABReport: str | None
    CHNumber: datetime | None
    MSOA_code: str | None
    LSOA_code: str | None
    FSM: datetime | None
    AccreditationExpiryDate: datetime | None
    Linked_establishments: str | None

    @classmethod
    def parse_row(cls, row: dict) -> t.Self:
        """Parse a single row into a DataModel instance."""
        # Convert all empty strings to None
        row = {k: v if v != "" else None for k, v in row.items()}
        mapped_row = {
            "URN": row.get("URN"),
            "LA_code": row.get("LA (code)"),
            "LA": row.get("LA (name)"),
            "EstablishmentNumber": row.get("EstablishmentNumber"),
            "EstablishmentName": row.get("EstablishmentName"),
            "TypeOfEstablishment": row.get("TypeOfEstablishment (name)"),
            "EstablishmentTypeGroup": row.get("EstablishmentTypeGroup (name)"),
            "EstablishmentStatus": row.get("EstablishmentStatus (name)"),
            "ReasonEstablishmentOpened": row.get("ReasonEstablishmentOpened (name)"),
            # DD-MM-YYYY
            "OpenDate": nta_strptime_to_dt_utc(row.get("OpenDate"), "%d-%m-%Y"),
            "ReasonEstablishmentClosed": row.get("ReasonEstablishmentClosed (name)"),
            "CloseDate": nta_strptime_to_dt_utc(row.get("CloseDate"), "%d-%m-%Y"),
            "PhaseOfEducation": row.get("PhaseOfEducation (name)"),
            "StatutoryLowAge": row.get("StatutoryLowAge"),
            "StatutoryHighAge": row.get("StatutoryHighAge"),
            "Boarders": row.get("Boarders (name)"),
            "NurseryProvision": row.get("NurseryProvision (name)"),
            "OfficialSixthForm": row.get("OfficialSixthForm (name)"),
            "Gender": row.get("Gender (name)"),
            "ReligiousCharacter": row.get("ReligiousCharacter (name)"),
            "ReligiousEthos": row.get("ReligiousEthos (name)"),
            "Diocese": row.get("Diocese (name)"),
            "AdmissionsPolicy": row.get("AdmissionsPolicy (name)"),
            "SchoolCapacity": row.get("SchoolCapacity"),
            "SpecialClasses": row.get("SpecialClasses (name)"),
            # DD-MM-YYYY
            "CensusDate": nta_strptime_to_dt_utc(row.get("CensusDate"), "%d-%m-%Y"),
            "NumberOfPupils": row.get("NumberOfPupils"),
            "NumberOfBoys": row.get("NumberOfBoys"),
            "NumberOfGirls": row.get("NumberOfGirls"),
            "PercentageFSM": row.get("PercentageFSM"),
            "TrustSchoolFlag": row.get("TrustSchoolFlag (name)"),
            "Trusts": row.get("Trusts (name)"),
            "SchoolSponsorFlag": row.get("SchoolSponsorFlag (name)"),
            "SchoolSponsors": row.get("SchoolSponsors (name)"),
            "FederationFlag": row.get("FederationFlag (name)"),
            "Federations": row.get("Federations (name)"),
            "UKPRN": row.get("UKPRN"),
            "FEHEIdentifier": row.get("FEHEIdentifier"),
            "FurtherEducationType": row.get("FurtherEducationType (name)"),
            "OfstedLastInsp": nta_strptime_to_dt_utc(row.get("OfstedLastInsp"), "%d-%m-%Y"),
            # DD-MM-YYYY
            "LastChangedDate": nta_strptime_to_dt_utc(row.get("LastChangedDate"), "%d-%m-%Y"),
            "Street": row.get("Street"),
            "Locality": row.get("Locality"),
            "Address3": row.get("Address3"),
            "Town": row.get("Town"),
            "County": row.get("County (name)"),
            "Postcode": row.get("Postcode"),
            "SchoolWebsite": row.get("SchoolWebsite"),
            "TelephoneNum": row.get("TelephoneNum"),
            "HeadTitle": row.get("HeadTitle (name)"),
            "HeadFirstName": row.get("HeadFirstName"),
            "HeadLastName": row.get("HeadLastName"),
            "HeadPreferredJobTitle": row.get("HeadPreferredJobTitle"),
            "BSOInspectorateName": row.get("BSOInspectorateName (name)"),
            "InspectorateReport": row.get("InspectorateReport"),
            "DateOfLastInspectionVisit": nta_strptime_to_dt_utc(
                row.get("DateOfLastInspectionVisit"), "%d-%m-%Y"
            ),
            "NextInspectionVisit": row.get("NextInspectionVisit"),
            "TeenMoth": row.get("TeenMoth (name)"),
            "TeenMothPlaces": row.get("TeenMothPlaces"),
            "CCF": row.get("CCF (name)"),
            "SENPRU": row.get("SENPRU (name)"),
            "EBD": row.get("EBD (name)"),
            "PlacesPRU": row.get("PlacesPRU"),
            "FTProv": row.get("FTProv (name)"),
            "EdByOther": row.get("EdByOther (name)"),
            "Section41Approved": row.get("Section41Approved (name)"),
            "SEN1": row.get("SEN1 (name)"),
            "SEN2": row.get("SEN2 (name)"),
            "SEN3": row.get("SEN3 (name)"),
            "SEN4": row.get("SEN4 (name)"),
            "SEN5": row.get("SEN5 (name)"),
            "SEN6": row.get("SEN6 (name)"),
            "SEN7": row.get("SEN7 (name)"),
            "SEN8": row.get("SEN8 (name)"),
            "SEN9": row.get("SEN9 (name)"),
            "SEN10": row.get("SEN10 (name)"),
            "SEN11": row.get("SEN11 (name)"),
            "SEN12": row.get("SEN12 (name)"),
            "SEN13": row.get("SEN13 (name)"),
            "TypeOfResourcedProvision": row.get("TypeOfResourcedProvision (name)"),
            "ResourcedProvisionOnRoll": row.get("ResourcedProvisionOnRoll"),
            "ResourcedProvisionCapacity": row.get("ResourcedProvisionCapacity"),
            "SenUnitOnRoll": row.get("SenUnitOnRoll"),
            "SenUnitCapacity": row.get("SenUnitCapacity"),
            "GOR": row.get("GOR (name)"),
            "DistrictAdministrative": row.get("DistrictAdministrative (name)"),
            "AdministrativeWard": row.get("AdministrativeWard (name)"),
            "ParliamentaryConstituency": row.get("ParliamentaryConstituency (name)"),
            "UrbanRural": row.get("UrbanRural (name)"),
            "GSSLACode": row.get("GSSLACode (name)"),
            "Easting": row.get("Easting"),
            "Northing": row.get("Northing"),
            "MSOA": row.get("MSOA (name)"),
            "LSOA": row.get("LSOA (name)"),
            "InspectorateName": row.get("InspectorateName (name)"),
            "SENStat": row.get("SENStat"),
            "SENNoStat": row.get("SENNoStat"),
            "PropsName": row.get("PropsName"),
            "OfstedRating": row.get("OfstedRating (name)"),
            "Country": row.get("Country (name)"),
            "UPRN": row.get("UPRN"),
            "SiteName": row.get("SiteName"),
            "QABName": row.get("QABName (name)"),
            "EstablishmentAccredited": row.get("EstablishmentAccredited (name)"),
            "QABReport": row.get("QABReport"),
            "CHNumber": row.get("CHNumber"),
            "MSOA_code": row.get("MSOA (code)"),
            "LSOA_code": row.get("LSOA (code)"),
            "FSM": row.get("FSM"),
            "AccreditationExpiryDate": nta_strptime_to_dt_utc(
                row.get("AccreditationExpiryDate"), "%d-%m-%Y"
            ),
            "Linked_establishments": row.get("Linked establishments"),
        }
        return cls.model_validate(mapped_row)

    @cached_property
    def building(self) -> domain_location.Building | None:
        """Convert SchoolSchema to a Building entity."""
        if not self.UPRN:
            logger.debug("Cannot convert SchoolSchema to Building entity without UPRN")
            return None

        if self.Easting is None or self.Northing is None:
            location = None
        else:
            lat, lng = OSGB36toWGS84(E=self.Easting, N=self.Northing)
            location = domain_location.Location(
                latitude=lat,
                longitude=lng,
            )

        registration_number = str(int(float(self.UPRN)))

        return domain_location.Building(
            id=domain_location.BuildingId.build(registration_number),
            registration_number=registration_number,
            address=domain_location.Address(
                street=self.Street,
                county=self.County,
                locality=self.Locality,
                town_city=self.Town,
                district=self.DistrictAdministrative,
                postcode=self.Postcode,
                country=COUNTRY,
            ),
            location=location,
        )

    def map_enum(self, mapped_enum: type[enum.StrEnum], value: str | None) -> t.Any | None:
        if value is None:
            return None
        try:
            return mapped_enum(value)
        except ValueError:
            # Handle special cases like "NONE" or invalid values here
            if value in ["None", "Not applicable", "Insufficient evidence"]:
                return None

            raise  # Re-raise if it's an unexpected value

    @cached_property
    def school(self) -> domain_school.School | None:
        """Convert SchoolSchema to a School entity."""
        if not self.UPRN:
            logger.debug("Cannot convert SchoolSchema to School entity without UPRN", school=self)
            return None

        if not self.URN:
            logger.debug("Cannot convert SchoolSchema to School entity without URN", school=self)
        building_id_reg_num = str(int(float(self.UPRN)))
        return domain_school.School(
            id=domain_school.SchoolId.build(self.URN),
            building_id=domain_location.BuildingId.build(building_id_reg_num),
            name=self.EstablishmentName,
            registration_number=self.URN,
            school_type_group=self.map_enum(
                domain_school.SchoolTypeGroup, str(self.EstablishmentTypeGroup)
            ),
            school_open=self.map_enum(domain_school.SchoolOpen, str(self.EstablishmentStatus)),
            open_date=self.OpenDate,
            close_date=self.CloseDate,
            school_type=self.map_enum(domain_school.SchoolType, str(self.PhaseOfEducation)),
            min_age=self.StatutoryLowAge,
            max_age=self.StatutoryHighAge,
            boarding=self.map_enum(domain_school.Boarding, str(self.Boarders)),
            has_nursery=self.NurseryProvision == NurseryProvision.HAS_NURSERY_CLASSES,
            has_sixth_form=self.OfficialSixthForm == OfficialSixthForm.HAS_A_SIXTH_FORM,
            gender=self.map_enum(domain_school.Gender, str(self.Gender)),
            religious_ethos=self.map_enum(domain_school.ReligiousEthos, str(self.ReligiousEthos)),
            religious_character=self.map_enum(
                domain_school.ReligiousCharacter, str(self.ReligiousCharacter)
            ),
            has_special_classes=self.SpecialClasses == SpecialClasses.HAS_SPECIAL_CLASSES,
            school_capacity=self.SchoolCapacity,
            number_of_pupils=self.NumberOfPupils,
            number_of_boys=self.NumberOfBoys,
            number_of_girls=self.NumberOfGirls,
            school_website=self.SchoolWebsite,
            telephone=self.TelephoneNum,
            sen1=self.map_enum(mapped_enum=domain_school.SEN1, value=str(self.SEN1)),
            sen2=self.map_enum(mapped_enum=domain_school.SEN2, value=str(self.SEN2)),
            sen3=self.map_enum(mapped_enum=domain_school.SEN3, value=str(self.SEN3)),
            sen4=self.map_enum(mapped_enum=domain_school.SEN4, value=str(self.SEN4)),
            sen5=self.map_enum(mapped_enum=domain_school.SEN5, value=str(self.SEN5)),
            sen6=self.map_enum(mapped_enum=domain_school.SEN6, value=str(self.SEN6)),
            sen7=self.map_enum(mapped_enum=domain_school.SEN7, value=str(self.SEN7)),
            sen8=self.map_enum(mapped_enum=domain_school.SEN8, value=str(self.SEN8)),
            sen9=self.map_enum(mapped_enum=domain_school.SEN9, value=str(self.SEN9)),
            sen11=self.map_enum(mapped_enum=domain_school.SEN11, value=str(self.SEN11)),
            sen10=self.map_enum(mapped_enum=domain_school.SEN10, value=str(self.SEN10)),
            sen12=self.map_enum(mapped_enum=domain_school.SEN12, value=str(self.SEN12)),
            sen13=self.map_enum(mapped_enum=domain_school.SEN13, value=str(self.SEN13)),
            next_inspection_date=self.NextInspectionVisit,
            school_rating_type=domain_school.SchoolRatingAgencyType.OFSTED,
        )

    @cached_property
    def school_rating(self) -> domain_school.SchoolRating | None:
        if self.school is not None and self.OfstedRating is not None:
            return domain_school.SchoolRating(
                id=domain_school.SchoolRatingId.new(),
                school_id=self.school.id,
                rating=self.map_enum(domain_school.Rating, str(self.OfstedRating)),
                date_of_inspection=self.OfstedLastInsp,
            )
        return None
