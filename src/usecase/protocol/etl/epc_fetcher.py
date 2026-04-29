import typing as t

from src.domain import epc as domain_epc
from src.domain import location as domain_location


class PEpcFetcher(t.Protocol):
    def get_epc(
        self,
    ) -> t.Iterator[tuple[domain_location.Building, domain_epc.Epc]]: ...
