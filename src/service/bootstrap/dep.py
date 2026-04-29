import pathlib

from sqlalchemy.orm import Session

from src.adapter.data_source.data_source import (
    ExternalDataFileDataSource,
    LocalFileDataSource,
    PFileDataSource,
)
from src.adapter.data_source.uk.crime.crime_dataset import CrimeDataset
from src.adapter.data_source.uk.crime.crime_fetcher import CrimeFetcher
from src.adapter.data_source.uk.epc import epc as epc_data_source
from src.adapter.data_source.uk.epc.building_fetcher import EpcBuildingFetcher
from src.adapter.data_source.uk.epc.epc_fetcher import EpcFetcher
from src.adapter.data_source.uk.estate_agent.benhams.benhams import Benhams
from src.adapter.data_source.uk.historical_house_price import (
    historic_house_price as historic_house_price_data_source,
)
from src.adapter.data_source.uk.historical_house_price.building_fetcher import (
    HistoricHousePriceBuildingFetcher,
)
from src.adapter.data_source.uk.historical_house_price.historical_house_price_match_uprn import (
    HistoricHousePriceMatchUPRN,
)
from src.adapter.data_source.uk.historical_house_price.house_transaction_fetcher import (
    HouseTransactionFetcher,
)
from src.adapter.data_source.uk.on_the_market_house_generate_content.llm_generate_content import (
    LLMGenerateContent,
)
from src.adapter.data_source.uk.poi.poi import POIDataset
from src.adapter.data_source.uk.postcode_lookup import (
    postcode_lookup as postcode_lookup_data_source,
)
from src.adapter.data_source.uk.school.school.building_fetcher import SchoolBuildingFetcher
from src.adapter.data_source.uk.school.school.school_dataset import SchoolDataset
from src.adapter.data_source.uk.school.school.school_fetcher import SchoolFetcher
from src.adapter.data_source.uk.uprn.building_fetcher import UPRNBuildingFetcher
from src.adapter.data_source.uk.uprn.uprn_dataset import UprnDataset
from src.adapter.extract_llm.openai_llm import OpenAILLM
from src.adapter.file_operation.gcs import GCS
from src.adapter.geocode.google import GoogleGeocode
from src.adapter.http.http_request import HttpRequest
from src.adapter.repository.crime import CrimeRepository
from src.adapter.repository.epc import EpcRepository
from src.adapter.repository.etl import ETLJobRepository
from src.adapter.repository.file import FileRepository
from src.adapter.repository.house import (
    AgentRepository,
    HouseRepository,
    HouseTransactionRepository,
    OnTheMarketRepository,
)
from src.adapter.repository.location import BuildingRepository, PostcodeLookupRepository
from src.adapter.repository.poi import POIRepository
from src.adapter.repository.school import SchoolRatingRepository, SchoolRepository
from src.adapter.session.postgresql_session_manager import PostgreSQLSessionManager
from src.common import config as common_config
from src.domain.types import URI
from src.usecase.protocol.etl.extract_llm import PExtractLLM
from src.usecase.protocol.etl.poi_fetcher import PPOIFetcher
from src.usecase.protocol.etl.scraped_house import PGenerateContent, PGetScrapedHouse
from src.usecase.protocol.geocode import PGeocode
from src.usecase.protocol.repo.session import PSession


def session_manager() -> PSession:
    return PostgreSQLSessionManager(db_url=common_config.config.DB_CONFIG.sqlalchemy_url)


def get_postcode_lookup_repo(session: Session) -> PostcodeLookupRepository:
    return PostcodeLookupRepository(session)


def get_house_repo(session: Session) -> HouseRepository:
    return HouseRepository(session)


def get_building_repo(session: Session) -> BuildingRepository:
    return BuildingRepository(session)


def get_school_repo(session: Session) -> SchoolRepository:
    return SchoolRepository(session)


def get_school_rating_repo(session: Session) -> SchoolRatingRepository:
    return SchoolRatingRepository(session)


def get_epc_repo(session: Session) -> EpcRepository:
    return EpcRepository(session)


def get_etl_job_repo(session: Session) -> ETLJobRepository:
    return ETLJobRepository(session)


def get_poi_repo(session: Session) -> POIRepository:
    return POIRepository(session)


def get_poi_datasource() -> PFileDataSource:
    return ExternalDataFileDataSource(
        external_data_directory=get_gcs_provider(),
        remote_path=URI("data_source/uk/poi/poi_uk.zip"),
    )


def get_poi_fetcher(data_source: PFileDataSource) -> PPOIFetcher:
    return POIDataset(file_data_source=data_source)


def get_crime_repo(session: Session) -> CrimeRepository:
    return CrimeRepository(session)


def get_house_transaction_repo(session: Session) -> HouseTransactionRepository:
    return HouseTransactionRepository(session)


def get_agent_repo(session: Session) -> AgentRepository:
    return AgentRepository(session)


def get_on_the_market_repo(session: Session) -> OnTheMarketRepository:
    return OnTheMarketRepository(session)


def get_file_repo(session: Session) -> FileRepository:
    return FileRepository(session)


def get_vision_llm_extractor() -> PExtractLLM:
    return OpenAILLM(
        host=f"{common_config.config.LLM_CONFIG.HOST}:{common_config.config.LLM_CONFIG.PORT}",
        api_key=common_config.config.LLM_CONFIG.API_KEY,
    )


def get_on_the_house_generate_content() -> PGenerateContent:
    return LLMGenerateContent(extract_llm=get_vision_llm_extractor())


def get_geocoder() -> PGeocode:
    return GoogleGeocode()


def get_benhams_on_the_market_fetcher(path: pathlib.Path) -> PGetScrapedHouse:
    return Benhams(
        http_client=get_http_provider(),
        extract_llm=get_vision_llm_extractor(),
        gecoder=get_geocoder(),
        path=path,
    )


def get_house_transaction_fetcher() -> HouseTransactionFetcher:
    return HouseTransactionFetcher(historical_house_price_match_uprn=get_historical_data_uprn())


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


def get_epc_building_fetcher() -> EpcBuildingFetcher:
    return EpcBuildingFetcher(epc=get_epc_data())


def get_historic_house_price_building_fetcher() -> HistoricHousePriceBuildingFetcher:
    return HistoricHousePriceBuildingFetcher(
        historic_house_price_match_uprn=get_historical_data_uprn()
    )


def get_epc_fetcher() -> EpcFetcher:
    return EpcFetcher(ecp=get_epc_data())


def get_external_school_data_source() -> ExternalDataFileDataSource:
    return ExternalDataFileDataSource(
        external_data_directory=get_gcs_provider(),
        remote_path=URI("data_source/uk/school/school.csv"),
    )


def get_uk_data_source_school() -> SchoolDataset:
    return SchoolDataset(file_data_source=get_external_school_data_source())


def get_school_fetcher() -> SchoolFetcher:
    return SchoolFetcher(school_dataset=get_uk_data_source_school())


def get_school_building_fetcher() -> SchoolBuildingFetcher:
    return SchoolBuildingFetcher(school_dataset=get_uk_data_source_school())


def get_external_crime_data_source() -> ExternalDataFileDataSource:
    return ExternalDataFileDataSource(
        external_data_directory=get_gcs_provider(),
        remote_path=URI("data_source/uk/crime/crime.zip"),
    )


def get_local_crime_data_source() -> LocalFileDataSource:
    return LocalFileDataSource(local_path=pathlib.Path("/Users/asimpoptani/Downloads/crime.zip"))


def get_crime_dataset() -> CrimeDataset:
    return CrimeDataset(file_data_source=get_external_crime_data_source())


def get_crime_fetcher() -> CrimeFetcher:
    return CrimeFetcher(crime_dataset=get_crime_dataset())
