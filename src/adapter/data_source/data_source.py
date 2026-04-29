import pathlib
import typing as t

from src.adapter.protocol.http import PHttpClient
from src.domain.types import URI, URL
from src.usecase.protocol.external_data_directory import PExternalDataDirectory


class PFileDataSource(t.Protocol):
    def get_file(self, destination: pathlib.Path) -> pathlib.Path: ...


class PFolderDataSource(t.Protocol):
    def get_folder(self, destination: pathlib.Path) -> pathlib.Path: ...


class ExternalDataFileDataSource(PFileDataSource):
    def __init__(self, external_data_directory: PExternalDataDirectory, remote_path: URI) -> None:
        self._external_data_directory = external_data_directory
        self._remote_path = remote_path

    def get_file(self, destination: pathlib.Path) -> pathlib.Path:
        return self._external_data_directory.download_file_or_folder(
            file_path=self._remote_path, destination=destination
        )


class ExternalDataFolderDataSource(PFolderDataSource):
    def __init__(self, external_data_directory: PExternalDataDirectory, remote_path: URI) -> None:
        self._external_data_directory = external_data_directory
        self._remote_path = remote_path

    def get_folder(self, destination: pathlib.Path) -> pathlib.Path:
        return self._external_data_directory.download_file_or_folder(
            file_path=self._remote_path, destination=destination
        )


class LocalFileDataSource(PFileDataSource):
    def __init__(self, local_path: pathlib.Path) -> None:
        self._local_path = local_path

    def get_file(self, destination: pathlib.Path) -> pathlib.Path:
        return self._local_path


class LocalFolderDataSource(PFolderDataSource):
    def __init__(self, local_path: pathlib.Path) -> None:
        self._local_path = local_path

    def get_folder(self, destination: pathlib.Path) -> pathlib.Path:
        return self._local_path


class HttpFileDataSource(PFileDataSource):
    def __init__(self, http_provider: PHttpClient, remote_path: URL) -> None:
        self._http_provider = http_provider
        self._remote_path = remote_path

    def get_file(self, destination: pathlib.Path) -> pathlib.Path:
        return self._http_provider.download_file(self._remote_path, destination)
