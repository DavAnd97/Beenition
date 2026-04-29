from sqlalchemy.orm import Session

from src.adapter.data_source.uk.epc import epc as epc_data_source
from src.adapter.data_source.uk.historical_house_price import (
    historic_house_price as historic_house_price_data_source,
)
from src.adapter.data_source.uk.historical_house_price.historical_house_price_match_uprn import (
    HistoricHousePriceMatchUPRN,
)
from src.adapter.data_source.uk.postcode_lookup import (
    postcode_lookup as postcode_lookup_data_source,
)
from src.adapter.data_source.uk.uprn.building_fetcher import UPRNBuildingFetcher
from src.adapter.data_source.uk.uprn.uprn_dataset import UprnDataset
from src.adapter.file_operation.gcs import GCS
from src.adapter.http.http_request import HttpRequest
from src.adapter.repository.house import HouseRepository, HouseTransactionRepository
from src.adapter.repository.location import PostcodeLookupRepository
from src.adapter.session.postgresql_session_manager import PostgreSQLSessionManager
from src.common import config as common_config
from src.usecase.protocol.repo.session import PSession


def session_manager() -> PSession:
    return PostgreSQLSessionManager(db_url=common_config.config.DB_CONFIG.sqlalchemy_url)


def get_postcode_lookup_repo(session: Session) -> PostcodeLookupRepository:
    return PostcodeLookupRepository(session)


def get_house_repo(session: Session) -> HouseRepository:
    return HouseRepository(session)


def get_house_transaction_repo(session: Session) -> HouseTransactionRepository:
    return HouseTransactionRepository(session)


def get_http_provider() -> HttpRequest:
    return HttpRequest()


def get_postcode_lookup_data() -> postcode_lookup_data_source.PostcodeLookup:
    http_provider = get_http_provider()
    return postcode_lookup_data_source.PostcodeLookup(http_provider=http_provider)


def get_gcs_provider() -> GCS:
    return GCS(
        bucket_name=common_config.config.GCS_CONFIG.BUCKET_NAME,
        project_id=common_config.config.GCS_CONFIG.PROJECT_ID,
    )


def get_epc_data() -> epc_data_source.EPC:
    data_provider = get_gcs_provider()
    return epc_data_source.EPC(data_provider=data_provider)


def get_historic_price_data() -> historic_house_price_data_source.HistoricHousePrice:
    http_provider = get_http_provider()
    return historic_house_price_data_source.HistoricHousePrice(http_provider=http_provider)


def get_historic_uprn_data() -> HistoricHousePriceMatchUPRN:
    historic_house_price = get_historic_price_data()
    data_provider = get_gcs_provider()
    return HistoricHousePriceMatchUPRN(
        historical_house_price=historic_house_price, data_provider=data_provider
    )


def get_uprn_dataset() -> UprnDataset:
    data_provider = get_http_provider()
    return UprnDataset(http_provider=data_provider)


def get_uprn_building_fetcher() -> UPRNBuildingFetcher:
    return UPRNBuildingFetcher(uprn_dataset=get_uprn_dataset())


def get_historical_data_uprn() -> HistoricHousePriceMatchUPRN:
    data_provider = get_gcs_provider()
    return HistoricHousePriceMatchUPRN(
        historical_house_price=get_historic_price_data(), data_provider=data_provider
    )
