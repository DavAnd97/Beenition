import typing as t

from src.domain import location as domain_location
from src.domain import school as domain_school


class PSchoolFetcher(t.Protocol):
    def get_school(
        self,
    ) -> t.Iterator[
        tuple[domain_location.Building, domain_school.School, domain_school.SchoolRating | None]
    ]: ...
