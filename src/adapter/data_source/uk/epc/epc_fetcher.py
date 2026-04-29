import typing as t

from loguru import logger

from src.adapter.data_source.uk.epc.epc import EPC
from src.domain import epc as domain_epc
from src.domain import location as domain_location
from src.usecase.protocol.etl.epc_fetcher import PEpcFetcher


class EpcFetcher(PEpcFetcher):
    def __init__(self, ecp: EPC) -> None:
        self._ecp = ecp

    def get_epc(
        self,
    ) -> t.Iterator[tuple[domain_location.Building, domain_epc.Epc]]:
        for epc_schema in self._ecp.get_epc_data():
            building = epc_schema.building
            epc = epc_schema.epc

            if building is not None and epc is not None:
                yield (building, epc)
            else:
                logger.warning(
                    "Missing building or epc data",
                    epc_schema=epc_schema,
                    building=epc_schema.building,
                    epc=epc_schema.epc,
                )
