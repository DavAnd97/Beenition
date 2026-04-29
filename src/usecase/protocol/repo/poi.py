import typing as t

from src.domain.location import Location
from src.domain.poi import POI, Category
from src.usecase.protocol.repo.entity import PBatchCRUDRepository


class PPOIRepo(PBatchCRUDRepository[POI], t.Protocol):
    def location_search_radius_meters(
        self, location: Location, radius: float, category: list[Category]
    ) -> t.Iterator[POI]: ...
