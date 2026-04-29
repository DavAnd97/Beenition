import datetime
import pathlib
import typing as t

from pydantic import BaseModel

from src.adapter.data_source.data_source import PFileDataSource
from src.domain.types import URL


class Report(BaseModel):
    # This is a lazy implementation of the Report model
    report_type: str
    status: str | None
    report_date: datetime.datetime | None
    get_datasource: t.Callable[[], PFileDataSource]
    link: URL | None = None

    def file(self, destination: pathlib.Path) -> pathlib.Path:
        return self.get_datasource().get_file(destination)


class PGetSchoolReport(t.Protocol):
    def get_reports(self, school_registration_number: str) -> list[Report] | None: ...
