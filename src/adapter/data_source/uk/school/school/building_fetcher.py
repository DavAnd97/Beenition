import typing as t

from loguru import logger

from src.adapter.data_source.uk.school.school.school_dataset import SchoolDataset
from src.domain import location as location_domain
from src.usecase.protocol.etl.building_fetcher import PBuildingFetcher


class SchoolBuildingFetcher(PBuildingFetcher):
    COUNTRY = location_domain.Country.GB

    def __init__(self, school_dataset: SchoolDataset) -> None:
        self._school_dataset = school_dataset

    def get_buildings(self) -> t.Iterator[location_domain.Building]:
        for school_dataset in self._school_dataset.get_schools():
            building = school_dataset.building
            if building:
                yield building
            else:
                logger.warning(
                    "School Dataset does not have a registration number."
                    " We will skip this building for now",
                    school_dataset=school_dataset,
                )
