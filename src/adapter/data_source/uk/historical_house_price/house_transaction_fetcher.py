import typing as t

from src.adapter.data_source.uk.historical_house_price.historical_house_price_match_uprn import (
    HistoricHousePriceMatchUPRN,
)
from src.domain import house as domain_house
from src.domain import location as domain_location
from src.usecase.protocol.etl.house_transaction_fetcher import PHouseTransactionFetcher

if t.TYPE_CHECKING:
    from src.adapter.data_source.uk.historical_house_price.schema import PricePaidDataUPRN


class HouseTransactionFetcher(PHouseTransactionFetcher):
    def __init__(self, historical_house_price_match_uprn: HistoricHousePriceMatchUPRN) -> None:
        self._historical_house_price_match_uprn = historical_house_price_match_uprn

    def get_transactions(
        self,
    ) -> t.Iterator[
        tuple[domain_location.Building, domain_house.House, domain_house.HouseTransaction]
    ]:
        price_paid: PricePaidDataUPRN
        for (
            price_paid
        ) in self._historical_house_price_match_uprn.get_historical_price_match_with_uprn():
            building = price_paid.building
            house = price_paid.house_domain
            transaction = price_paid.to_house_transaction_domain()
            yield building, house, transaction
