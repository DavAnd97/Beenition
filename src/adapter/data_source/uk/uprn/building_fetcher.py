import typing as t

from src.adapter.data_source.uk.uprn.uprn_dataset import UprnDataset
from src.domain import location as location_domain
from src.usecase.protocol.etl.building_fetcher import PBuildingFetcher


class UPRNBuildingFetcher(PBuildingFetcher):
    COUNTRY = location_domain.Country.GB

    def __init__(self, uprn_dataset: UprnDataset) -> None:
        self._uprn_dataset = uprn_dataset

    def get_buildings(self) -> t.Iterator[location_domain.Building]:
        for uprn_data in self._uprn_dataset.get_uprn_data():
            yield location_domain.Building(
                id=location_domain.BuildingId.build(str(uprn_data.UPRN)),
                registration_number=str(uprn_data.UPRN),
                location=location_domain.Location(
                    latitude=uprn_data.LATITUDE,
                    longitude=uprn_data.LONGITUDE,
                ),
                address=location_domain.Address(
                    country=UPRNBuildingFetcher.COUNTRY,
                ),
            )
