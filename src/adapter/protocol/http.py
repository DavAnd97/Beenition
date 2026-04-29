import pathlib
from typing import Any, Protocol

import pydantic

from src.domain.exception import HTTPError
from src.domain.types import URL

HTTP_ERROR_BOUND = 400

DEFAULT_TIMEOUT = 30


class HttpData(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="allow")
    headers: dict[str, Any] | None = pydantic.Field(default=None)
    data: dict[str, Any] | None = pydantic.Field(default=None)
    params: dict[str, Any] | None = pydantic.Field(default=None)
    timeout: int | None = pydantic.Field(default=DEFAULT_TIMEOUT)


class HttpResponse(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="allow")
    status_code: int
    headers: dict[str, Any]
    body: str
    content: bytes | None = None

    def raise_for_status(self) -> None:
        if self.status_code >= HTTP_ERROR_BOUND:
            msg = f"HTTP {self.status_code} - {self.body}"
            raise HTTPError(msg)


class PHttpClient(Protocol):
    def get(self, url: URL, data: HttpData | None = None) -> HttpResponse: ...

    def post(self, url: URL, data: HttpData | None = None) -> HttpResponse: ...

    def download_file(
        self, url: URL, file_location: pathlib.Path, data: HttpData | None = None
    ) -> pathlib.Path: ...
