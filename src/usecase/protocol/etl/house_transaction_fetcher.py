import typing as t

from src.domain import house as domain_house
from src.domain import location as domain_location


class PHouseTransactionFetcher(t.Protocol):
    def get_transactions(
        self,
    ) -> t.Iterator[
        tuple[domain_location.Building, domain_house.House, domain_house.HouseTransaction]
    ]: ...
