import factory
from factory import fuzzy

from src.domain import crime as crime_domain
from test.factory.location import LocationFactory


class CrimeIdFactory(factory.Factory):
    class Meta:
        model = crime_domain.CrimeId

    entity_id_prefix = "crime"
    value = factory.Faker("uuid4")
    prefix = "crime"


class CrimeFactory(factory.Factory):
    class Meta:
        model = crime_domain.Crime

    id = factory.SubFactory(CrimeIdFactory)
    location = factory.SubFactory(LocationFactory)
    crime_type = fuzzy.FuzzyChoice(crime_domain.CrimeType)
    registration_number = factory.Faker("uuid4")
    reported_at = factory.Faker("date_time")
