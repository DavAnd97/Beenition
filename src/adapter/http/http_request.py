import pathlib
from enum import StrEnum

import requests
from loguru import logger

from src.adapter.protocol import http as http_protocol
from src.adapter.protocol.http import HttpData
from src.domain.types import URL

CHUNK_SIZE = 8192


class HttpRequest(http_protocol.PHttpClient):
    class Method(StrEnum):
        GET = "get"
        POST = "post"

    @staticmethod
    def _request(
        url: URL, data: http_protocol.HttpData | None, method: str
    ) -> http_protocol.HttpResponse:
        if data is None:
            data = http_protocol.HttpData()
        logger.debug(f"Requesting {method} {url}", data=data, method=method, url=url)
        response = requests.request(
            method,
            str(url),
            headers=data.headers,
            data=data.data,
            params=data.params,
            timeout=data.timeout,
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
        logger.debug(
            f"Downloading file from {url} to {file_location}", url=url, file_location=file_location
        )
        if data is None:
            data = HttpData()
        response = requests.get(str(url), **data.model_dump(), stream=True)  # noqa: S113
        response.raise_for_status()
        with pathlib.Path.open(file_location, "wb") as file:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                file.write(chunk)
        logger.debug(
            f"Downloaded file from {url} to {file_location}", url=url, file_location=file_location
        )
        return file_location
