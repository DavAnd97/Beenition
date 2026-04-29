import typing as t
from datetime import datetime

from src.domain.crime import Crime
from src.domain.location import Location
from src.usecase.protocol.repo.entity import PBatchCRUDRepository


class PCrimeRepo(PBatchCRUDRepository[Crime], t.Protocol):
    def location_search_radius_meters(
        self, location: Location, radius: float, since: datetime
    ) -> t.Iterator[Crime]: ...
