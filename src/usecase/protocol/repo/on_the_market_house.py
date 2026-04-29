import typing as t

from src.domain.common import EPCRating, SortBy
from src.domain.house import HoldType, OnTheMarketHouse, TransactionType
from src.domain.location import Location
from src.usecase.protocol.repo.entity import PCRUDRepository


class POnTheMarketHouseRepo(PCRUDRepository[OnTheMarketHouse], t.Protocol):
    def location_search_radius_meters(
        self, location: Location, radius: float
    ) -> t.Iterator[OnTheMarketHouse]: ...

    def search(
        self,
        query: str | None,
        location: Location | None,
        min_price: float | None,
        max_price: float | None,
        min_bedrooms: int | None,
        max_bedrooms: int | None,
        epc_rating: list[EPCRating],
        hold_type: HoldType | None,
        sort_by: SortBy,
        transaction_type: TransactionType,
        radius: float = 0.03,
        live: bool = True,  # noqa: FBT001, FBT002
        **kwargs: t.Any,
    ) -> t.Iterator[OnTheMarketHouse]: ...
