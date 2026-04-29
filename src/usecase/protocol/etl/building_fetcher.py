import typing as t

from src.domain import location as location_domain


class PBuildingFetcher(t.Protocol):
    def get_buildings(self) -> t.Iterator[location_domain.Building]: ...
