import datetime
import typing as t

from src.domain.crime import Crime
from src.domain.location import Location
from src.usecase.protocol.repo.crime import PCrimeRepo


class CrimeSearchUseCase:
    def __init__(self, crime_repo: PCrimeRepo) -> None:
        self.crime_repo = crime_repo

    def location_search_radius_meters(
        self, location: Location, radius: float, since: datetime.datetime
    ) -> t.Iterator[Crime]:
        return self.crime_repo.location_search_radius_meters(
            location=location, radius=radius, since=since
        )
