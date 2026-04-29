import typing as t

from loguru import logger

from src.adapter.data_source.uk.school.school.school_dataset import SchoolDataset
from src.domain import (
    location as domain_location,
)
from src.domain import (
    location as location_domain,
)
from src.domain import (
    school as domain_school,
)
from src.usecase.protocol.etl.school_fetcher import PSchoolFetcher


class SchoolFetcher(PSchoolFetcher):
    COUNTRY = location_domain.Country.GB

    def __init__(self, school_dataset: SchoolDataset) -> None:
        self._school_dataset = school_dataset

    def get_school(
        self,
    ) -> t.Iterator[
        tuple[domain_location.Building, domain_school.School, domain_school.SchoolRating | None]
    ]:
        for schema in self._school_dataset.get_schools():
            building = schema.building
            school = schema.school
            school_rating = schema.school_rating
            if building and school:
                yield building, school, school_rating
            else:
                logger.debug(
                    "School Dataset does not have a registration number."
                    " We will skip this building for now",
                    school_dataset=schema,
                )
