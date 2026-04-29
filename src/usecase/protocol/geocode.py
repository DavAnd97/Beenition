import typing as t

from src.domain.location import Location


class PGeocode(t.Protocol):
    def get_location(self, address: str) -> Location | None: ...
