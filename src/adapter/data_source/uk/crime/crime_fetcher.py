import typing as t

from loguru import logger

from src.adapter.data_source.uk.crime.crime_dataset import CrimeDataset
from src.domain import crime as domain_crime
from src.usecase.protocol.etl.crime_fetcher import PCrimeFetcher


class CrimeFetcher(PCrimeFetcher):
    def __init__(self, crime_dataset: CrimeDataset) -> None:
        self._crime_dataset = crime_dataset

    def get_crimes(self) -> t.Iterator[domain_crime.Crime]:
        for crime_schema in self._crime_dataset.get_street_crimes():
            crime = crime_schema.crime
            if crime:
                yield crime
            else:
                logger.debug(
                    "CrimeId is none." "We will skip this crime for now",
                    crime=crime_schema,
                )
