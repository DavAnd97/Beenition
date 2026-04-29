import csv
import json
import pathlib
import tempfile
import typing as t

from src.adapter.data_source.uk.uprn.schema import UPRNSchema
from src.adapter.protocol.http import PHttpClient
from src.common import local_file_operation
from src.domain.types import URL


class UprnDataset:
    def __init__(self, http_provider: PHttpClient) -> None:
        self._http_provider = http_provider

    @property
    def download_url(self) -> URL:
        available_sources_response = self._http_provider.get(
            URL("https://api.os.uk/downloads/v1/products/OpenUPRN/downloads")
        )
        available_sources_response.raise_for_status()
        # Pick the json with the "format":"CSV"
        available_sources = json.loads(available_sources_response.body)
        retrieved_download_url: str | None = None
        for source in available_sources:
            if source["format"] == "CSV":
                retrieved_download_url = source["url"]
                break

        if retrieved_download_url is None:
            raise RuntimeError("No CSV download link found")
        return URL(retrieved_download_url)

    def download_zip_file(self, destination: pathlib.Path) -> pathlib.Path:
        response = self._http_provider.get(self.download_url)
        response.raise_for_status()
        with pathlib.Path.open(destination, "wb") as f:
            if response.content is None:
                raise RuntimeError("Empty response from the server")
            f.write(response.content)
        return destination

    def extract_zip_file(self, path: pathlib.Path, destination: pathlib.Path) -> pathlib.Path:
        return local_file_operation.unarchive_folder(
            archive_path=path, destination_folder=destination
        )

    def csv_reader(self, file: pathlib.Path) -> t.Iterator[dict[str, str]]:
        with file.open("r") as csv_file:
            reader = csv.DictReader(
                csv_file,
            )
            yield from reader

    def get_uprn_data(self) -> t.Iterator[UPRNSchema]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_path: pathlib.Path = pathlib.Path(tmpdirname)
            zip_file = self.download_zip_file(tmp_path / "uprn.zip")
            unzipped_folder = self.extract_zip_file(zip_file, tmp_path / "uprn")

            # Search for the csv file
            csv_file = None
            for file in unzipped_folder.iterdir():
                if file.suffix == ".csv":
                    csv_file = file
                    break
            if csv_file is None:
                raise RuntimeError("No CSV file found in the zip")

            csv_reader = self.csv_reader(csv_file)
            for data in csv_reader:
                if "\ufeffUPRN" in data:
                    data["UPRN"] = data.pop("\ufeffUPRN")
                yield UPRNSchema.model_validate(data)
