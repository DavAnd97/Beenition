import factory
from factory import fuzzy

from src.domain import school as domain_school
from test.factory.location import BuildingIdFactory


class SchoolIdFactory(factory.Factory[domain_school.SchoolId]):
    class Meta:
        model = domain_school.SchoolId

    entity_id_prefix = "school"
    value = factory.Faker("uuid4")
    prefix = "school"


class SchoolFactory(factory.Factory[domain_school.School]):
    class Meta:
        model = domain_school.School

    id = factory.SubFactory(SchoolIdFactory)
    building_id = factory.SubFactory(BuildingIdFactory)
    name = factory.Faker("company")
    school_type_group = fuzzy.FuzzyChoice(domain_school.SchoolTypeGroup)
    registration_number = factory.Faker("ean8")
    school_open = fuzzy.FuzzyChoice(domain_school.SchoolOpen)
    open_date = factory.Faker("date_time_this_century")
    close_date = factory.Faker("date_time_this_century")
    school_type = fuzzy.FuzzyChoice(domain_school.SchoolType)
    min_age = factory.Faker("random_int", min=3, max=18)
    max_age = factory.Faker("random_int", min=3, max=18)
    boarding = fuzzy.FuzzyChoice(domain_school.Boarding)
    has_nursery = factory.Faker("boolean")
    has_sixth_form = factory.Faker("boolean")
    gender = fuzzy.FuzzyChoice(domain_school.Gender)
    religious_ethos = fuzzy.FuzzyChoice(domain_school.ReligiousEthos)
    religious_character = fuzzy.FuzzyChoice(domain_school.ReligiousCharacter)
    has_special_classes = factory.Faker("boolean")
    school_capacity = factory.Faker("random_int", min=100, max=2000)
    number_of_pupils = factory.Faker("random_int", min=100, max=2000)
    number_of_boys = factory.Faker("random_int", min=50, max=1000)
    number_of_girls = factory.Faker("random_int", min=50, max=1000)
    school_website = factory.Faker("url")
    telephone = factory.Faker("phone_number")
    sen1 = fuzzy.FuzzyChoice(domain_school.SEN1)
    sen2 = fuzzy.FuzzyChoice(domain_school.SEN2)
    sen3 = fuzzy.FuzzyChoice(domain_school.SEN3)
    sen4 = fuzzy.FuzzyChoice(domain_school.SEN4)
    sen5 = fuzzy.FuzzyChoice(domain_school.SEN5)
    sen6 = fuzzy.FuzzyChoice(domain_school.SEN6)
    sen7 = fuzzy.FuzzyChoice(domain_school.SEN7)
    sen8 = fuzzy.FuzzyChoice(domain_school.SEN8)
    sen9 = fuzzy.FuzzyChoice(domain_school.SEN9)
    sen10 = fuzzy.FuzzyChoice(domain_school.SEN10)
    sen11 = fuzzy.FuzzyChoice(domain_school.SEN11)
    sen12 = fuzzy.FuzzyChoice(domain_school.SEN12)
    sen13 = fuzzy.FuzzyChoice(domain_school.SEN13)
    school_rating_type = fuzzy.FuzzyChoice(domain_school.SchoolRatingAgencyType)
    next_inspection_date = factory.Faker("date_time_this_century")


class SchoolRatingFactory(factory.Factory[domain_school.SchoolRating]):
    class Meta:
        model = domain_school.SchoolRating

    id = factory.LazyFunction(domain_school.SchoolRatingId.new)
    school_id = factory.LazyFunction(domain_school.SchoolId.new)
    rating = fuzzy.FuzzyChoice(domain_school.Rating)
    date_of_inspection = factory.Faker("date_time_this_century")
