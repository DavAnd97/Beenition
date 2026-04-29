import typing

from src.domain.location import Location
from src.domain.poi import POI, Category
from src.usecase.protocol.repo.poi import PPOIRepo


class POISearchUsecase:
    def __init__(self, poi_search_repository: PPOIRepo) -> None:
        self.poi_search_repository = poi_search_repository

    def location_search_radius_meters(
        self, location: Location, radius: float, category: list[Category]
    ) -> typing.Iterator[POI]:
        return self.poi_search_repository.location_search_radius_meters(location, radius, category)
