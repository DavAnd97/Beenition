import typing as t

from src.domain import crime as domain_crime


class PCrimeFetcher(t.Protocol):
    def get_crimes(self) -> t.Iterator[domain_crime.Crime]: ...
