import csv
import datetime
import pathlib
import tempfile
import typing as t

import retry
from loguru import logger

from src.adapter.data_source.uk.historical_house_price import schema
from src.adapter.protocol import http as http_protocol
from src.adapter.protocol.http import HttpData
from src.domain.types import URL

DATE_FORMAT = "%Y-%m-%d %H:%M"
DOWNLOAD_TIMEOUT = 20 * 60  # Wait a max of 20 mins

DEFAULT_LATEST_HOUSE_PRICES_URL = URL(
    "http://prod2.publicdata.landregistry.gov.uk.s3-website-eu-west-1.amazonaws.com/pp-complete.csv"
)


class HistoricHousePrice:
    def __init__(
        self,
        http_provider: http_protocol.PHttpClient,
        csv_file: URL = DEFAULT_LATEST_HOUSE_PRICES_URL,
    ) -> None:
        self._csv_file = csv_file
        self._http_provider = http_provider

    @retry.retry(
        tries=3,
        delay=1,
    )
    def download_file(self, dir: pathlib.Path) -> pathlib.Path:
        logger.info(f"Downloading CSV file from {self._csv_file}")
        file_location: pathlib.Path = self._http_provider.download_file(
            url=self._csv_file,
            data=HttpData(timeout=DOWNLOAD_TIMEOUT),
            file_location=dir / "pp-complete.csv",
        )
        logger.info(f"Downloaded CSV file from {self._csv_file}")
        return file_location

    def csv_reader(self, file: pathlib.Path) -> t.Iterator[dict[str, str]]:
        with file.open("r") as csv_file:
            reader = csv.DictReader(
                csv_file,
                fieldnames=[
                    "Transaction unique identifier",
                    "Price",
                    "Date of Transfer",
                    "Postcode",
                    "Property Type",
                    "Old/New",
                    "Duration",
                    "PAON",
                    "SAON",
                    "Street",
                    "Locality",
                    "Town/City",
                    "District",
                    "County",
                    "PPD Category Type",
                    "Record Status - monthly file only",
                ],
            )
            yield from reader

    def row_to_domain(self, row: dict[str, str]) -> schema.PricePaidData:
        # Convert enums and other fields
        property_type = schema.PropertyType(row["Property Type"]) if row["Property Type"] else None
        old_new = schema.OldNewType(row["Old/New"]) if row["Old/New"] else None
        duration = schema.DurationType(row["Duration"]) if row["Duration"] else None
        ppd_category_type = (
            schema.PPDCatType(row["PPD Category Type"]) if row["PPD Category Type"] else None
        )
        record_status = (
            schema.RecordStatus(row["Record Status - monthly file only"])
            if row["Record Status - monthly file only"]
            else None
        )
        return schema.PricePaidData(
            transaction_unique_identifier=row["Transaction unique identifier"],
            price=int(row["Price"]) if row["Price"] else None,
            date_of_transfer=datetime.datetime.strptime(
                row["Date of Transfer"],
                DATE_FORMAT,
            )
            .replace(tzinfo=datetime.UTC)
            .date()
            if row["Date of Transfer"]
            else None,
            postcode=row["Postcode"],
            property_type=property_type,
            old_new=old_new,
            duration=duration,
            paon=row["PAON"],
            saon=row["SAON"],
            street=row["Street"],
            locality=row["Locality"],
            town_city=row["Town/City"],
            district=row["District"],
            county=row["County"],
            ppd_category_type=ppd_category_type,
            record_status=record_status,
        )

    def get_price_data(self) -> t.Iterator[schema.PricePaidData]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            file_location = self.download_file(tmp_dir)
            reader = self.csv_reader(file_location)
            for row in reader:
                try:
                    yield self.row_to_domain(row)
                except Exception as e:
                    logger.error("Failed to convert price data to domain.", e=e)
                    continue
