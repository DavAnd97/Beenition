# pyright: reportIncompatibleVariableOverride=false
import factory
from factory import fuzzy

from src.domain import house as house_domain
from test.factory.location import BuildingIdFactory


class HouseFactory(factory.Factory[house_domain.House]):
    class Meta:
        model = house_domain.House

    id = factory.LazyFunction(house_domain.HouseId.new)
    building_id = factory.SubFactory(BuildingIdFactory)
    house_type = fuzzy.FuzzyChoice(house_domain.HouseType)
    new_build = factory.Faker("boolean")
    hold_type = fuzzy.FuzzyChoice(house_domain.HoldType)


class HouseTransactionFactory(factory.Factory[house_domain.HouseTransaction]):
    class Meta:
        model = house_domain.HouseTransaction

    id = factory.LazyFunction(house_domain.HouseTransactionId.new)
    house_id = factory.LazyFunction(house_domain.HouseId.new)
    price = factory.Faker("random_int", min=100000, max=1000000)
    date = factory.Faker("date_this_year")
    transaction_type = fuzzy.FuzzyChoice(house_domain.TransactionType)
    currency = fuzzy.FuzzyChoice(house_domain.Currency)
