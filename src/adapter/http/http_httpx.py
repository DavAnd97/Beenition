import pathlib
from enum import StrEnum

import httpx
from loguru import logger

from src.adapter.protocol import http as http_protocol
from src.adapter.protocol.http import HttpData
from src.domain.types import URL

CHUNK_SIZE = 8192


class HttpHttpx(http_protocol.PHttpClient):
    def __init__(self, auth: httpx.Auth | None = None, session: httpx.Client | None = None) -> None:
        self._session = session
        self.auth = auth

    @property
    def session(self) -> httpx.Client:
        if self._session is None:
            self._session = httpx.Client(auth=self.auth)
        return self._session

    class Method(StrEnum):
        GET = "get"
        POST = "post"

    def _request(
        self, url: URL, data: http_protocol.HttpData | None, method: Method
    ) -> http_protocol.HttpResponse:
        if data is None:
            data = http_protocol.HttpData()

        logger.debug(f"Requesting {method} {url}", data=data, method=method, url=url)
        response = self.session.request(
            method=str(method),
            url=str(url),
            **data.model_dump(exclude_none=True),
        )
        logger.debug(f"Request {method} {url} returned {response.status_code}", response=response)
        return http_protocol.HttpResponse(
            status_code=response.status_code,
            body=response.text,
            headers=dict(response.headers.items()),
            content=response.content,
        )

    def get(
        self, url: URL, data: http_protocol.HttpData | None = None
    ) -> http_protocol.HttpResponse:
        return self._request(url, data, self.Method.GET)

    def post(
        self, url: URL, data: http_protocol.HttpData | None = None
    ) -> http_protocol.HttpResponse:
        return self._request(url, data, self.Method.POST)

    def download_file(
        self, url: URL, file_location: pathlib.Path, data: HttpData | None = None
    ) -> pathlib.Path:
        if data is None:
            data = HttpData()
        with self.session.stream("GET", str(url), **data.model_dump(exclude_none=True)) as response:
            response.raise_for_status()
            with pathlib.Path.open(file_location, "wb") as file:
                for chunk in response.iter_bytes(chunk_size=CHUNK_SIZE):
                    file.write(chunk)
        return file_location
