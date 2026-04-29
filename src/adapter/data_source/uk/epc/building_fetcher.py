import typing as t

from loguru import logger

from src.adapter.data_source.uk.epc.epc import EPC
from src.domain import location as location_domain
from src.usecase.protocol.etl.building_fetcher import PBuildingFetcher


class EpcBuildingFetcher(PBuildingFetcher):
    COUNTRY = location_domain.Country.GB

    def __init__(self, epc: EPC) -> None:
        self._epc = epc

    def get_buildings(self) -> t.Iterator[location_domain.Building]:
        for epc_schema in self._epc.get_epc_data():
            building = epc_schema.building
            if building:
                yield building
            else:
                logger.warning(
                    "Epc Schema does not have a registration number."
                    " We will skip this building for now",
                    epc_schema=epc_schema,
                )
