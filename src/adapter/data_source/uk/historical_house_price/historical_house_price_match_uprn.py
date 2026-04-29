import pathlib
import tempfile
import typing as t

import pandas as pd
from loguru import logger

from src.adapter.data_source.uk.historical_house_price.historic_house_price import (
    HistoricHousePrice,
)
from src.adapter.data_source.uk.historical_house_price.schema import (
    PricePaidData,
    PricePaidDataUPRN,
)
from src.common import local_file_operation
from src.domain.types import URI
from src.usecase.protocol.external_data_directory import PExternalDataDirectory

HISTORICAL_HOUSE_PRICE_MATCH_URI = URI(
    "data_source/uk/historic_house_prices/ppdid_uprn_usrn.csv.zip"
)


class HistoricHousePriceMatchUPRN:
    def __init__(
        self,
        historical_house_price: HistoricHousePrice,
        data_provider: PExternalDataDirectory,
        zip_file: URI = HISTORICAL_HOUSE_PRICE_MATCH_URI,
    ) -> None:
        self._zip_file = zip_file
        self._data_provider = data_provider
        self._historical_house_price = historical_house_price

    def _download_zip_file(self, path: pathlib.Path) -> pathlib.Path:
        logger.info("Downloading Data")
        return self._data_provider.download_file_or_folder(
            file_path=self._zip_file, destination=path
        )

    def _extract_zip_file(self, path: pathlib.Path, destination: pathlib.Path) -> pathlib.Path:
        logger.info("Extracting Data")
        return local_file_operation.unarchive_folder(
            archive_path=path, destination_folder=destination / "data"
        )

    def get_historical_price_match_with_uprn(self) -> t.Iterator[PricePaidDataUPRN]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            zipped_merge_data = self._download_zip_file(pathlib.Path(tmpdirname))
            unzipped_merge_data = self._extract_zip_file(
                zipped_merge_data, pathlib.Path(tmpdirname)
            )
            merge_data = pd.read_csv(unzipped_merge_data / "ppdid_uprn_usrn.csv")
            historical_data_download = self._historical_house_price.download_file(
                pathlib.Path(tmpdirname)
            )

            historic_csv_reader = self._historical_house_price.csv_reader(historical_data_download)

            # Set the index for merge_data to transactionid
            merge_data = merge_data.set_index("transactionid")

            for data in historic_csv_reader:
                if data["Transaction unique identifier"] not in merge_data.index:
                    logger.warning(
                        "Transaction unique identifier  not found in merge data",
                        transaction_id=data["Transaction unique identifier"],
                    )
                    continue

                historic_uprn_data_dict = merge_data.loc[
                    data["Transaction unique identifier"]
                ].to_dict()

                price_paid: PricePaidData = self._historical_house_price.row_to_domain(data)
                yield PricePaidDataUPRN(
                    **price_paid.model_dump(), uprn=str(int(historic_uprn_data_dict["uprn"]))
                )
