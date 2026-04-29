import factory
from factory import fuzzy

from src.domain import etl as etl_domain


class ETLJobFactory(factory.Factory[etl_domain.ETLJob]):
    class Meta:
        model = etl_domain.ETLJob

    id = factory.LazyFunction(etl_domain.ETLJobId.new)
    name = factory.Faker("name")
    metadata = factory.Faker("pydict", value_types=[str, int, float, bool])
    status = fuzzy.FuzzyChoice(etl_domain.ETLStatus)


class ETLFileFactory(factory.Factory[etl_domain.ETLFile]):
    class Meta:
        model = etl_domain.ETLFile

    id = factory.LazyFunction(etl_domain.ETLFileId.new)
    file_name = factory.Faker("file_name")
    file_hash = factory.Faker("md5")
    status = fuzzy.FuzzyChoice(etl_domain.ETLStatus)
    etl_job_id = factory.LazyFunction(etl_domain.ETLJobId.new)
