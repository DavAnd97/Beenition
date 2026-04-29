import typing as t

from src.domain.location import Location
from src.domain.school import School
from src.usecase.protocol.repo.entity import PBatchCRUDRepository


class PSchoolRepo(PBatchCRUDRepository[School], t.Protocol):
    def location_search_radius_meters(
        self, location: Location, radius: float
    ) -> t.Iterator[School]: ...
