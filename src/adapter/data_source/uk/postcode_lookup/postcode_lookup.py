import csv
import pathlib
import tempfile
import typing as t

import retry
from loguru import logger

from src.adapter.data_source.uk.postcode_lookup.schema import ONSPDModel
from src.adapter.protocol import http as http_protocol
from src.common import local_file_operation
from src.domain.types import URL

DATE_FORMAT = "%Y-%m-%d %H:%M"

DEFAULT_LATEST_POSTCODE_LOOKUP_URL = URL(
    "https://www.arcgis.com/sharing/rest/content/items/265778cd85754b7e97f404a1c63aea04/data"
)

MAX_RETRIES = 3
RETRY_DELAY = 1


class PostcodeLookup:
    def __init__(
        self,
        http_provider: http_protocol.PHttpClient,
        csv_file: URL = DEFAULT_LATEST_POSTCODE_LOOKUP_URL,
    ) -> None:
        self._csv_file = csv_file
        self._http_provider = http_provider

    @retry.retry(
        tries=MAX_RETRIES,
        delay=RETRY_DELAY,
        logger=logger,  # type: ignore
    )
    def download_postcodes_location(self) -> t.Iterator[ONSPDModel]:
        try:
            response = self._http_provider.get(url=self._csv_file)
            response.raise_for_status()
            logger.info(f"Downloaded CSV file from {self._csv_file}")
        except Exception as e:
            logger.error(f"Failed to fetch the CSV file from {self._csv_file}: {e}")
            raise

        if not response.content:
            raise RuntimeError("Empty response from the server")

        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            archive_path = tmp_dir / "postcode_lookup.zip"
            unzipped_folder = tmp_dir / "postcode_lookup"
            unzipped_folder.mkdir(parents=True, exist_ok=True)

            try:
                with pathlib.Path.open(archive_path, "wb") as f:
                    f.write(response.content)
                local_file_operation.unarchive_folder(
                    archive_path=archive_path, destination_folder=unzipped_folder
                )
                logger.info(f"Unzipped the archive file to {unzipped_folder}")
            except Exception as e:
                logger.error(f"Failed to save or unzip the archive file: {e}")
                raise RuntimeError("Could not extract CSV data from the downloaded archive") from e

            dir_to_csv = unzipped_folder / "Data"
            if not dir_to_csv.exists() or not dir_to_csv.is_dir():
                logger.error(
                    f"Expected directory 'Data' not found in unzipped folder at {dir_to_csv}"
                )
                raise RuntimeError("CSV directory not found in the extracted files")

            csv_files = list(dir_to_csv.glob("*.csv"))
            if len(csv_files) != 1:
                logger.error(f"Expected one CSV file, found {len(csv_files)} files.")
                raise RuntimeError("Unexpected number of CSV files in the unzipped folder")

            csv_file = csv_files[0]
            logger.info(f"Processing CSV file: {csv_file}")

            with pathlib.Path.open(csv_file) as f:
                data = csv.DictReader(f)
                for row in data:
                    cleaned_row = {
                        key: value if value.strip() else None for key, value in row.items()
                    }
                    try:
                        yield ONSPDModel.model_validate(cleaned_row)
                    except ValueError as ve:
                        logger.warning(f"Validation failed for row: {row}. Error: {ve}")
