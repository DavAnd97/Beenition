import datetime

import pydantic
from loguru import logger

from src.domain.common import EPCRating, SortBy
from src.domain.file import File
from src.domain.house import Agent, HoldType, OnTheMarketHouse, OnTheMarketHouseId, TransactionType
from src.domain.types import URL
from src.usecase.protocol.external_data_directory import PExternalDataDirectory
from src.usecase.protocol.geocode import PGeocode
from src.usecase.protocol.repo.entity import PCRUDRepository
from src.usecase.protocol.repo.on_the_market_house import POnTheMarketHouseRepo


class SearchResult(pydantic.BaseModel):
    house: OnTheMarketHouse
    images: list[URL]
    epc_rating_image: URL | None
    floorplan_image: URL | None
    agent: Agent | None
    agent_logo: URL | None


class SearchSchema(pydantic.BaseModel):
    query: str
    transaction_type: TransactionType
    min_price: float | None = pydantic.Field(default=None)
    max_price: float | None = pydantic.Field(default=None)
    min_bedrooms: int | None = pydantic.Field(default=None)
    max_bedrooms: int | None = pydantic.Field(default=None)
    sort_by: SortBy
    hold_type: HoldType | None = pydantic.Field(default=None)
    epc_rating: list[EPCRating]
    radius: float | None = pydantic.Field(default=None)


class OnTheMarketSearchUsecase:
    def __init__(
        self,
        on_the_market_search_repository: POnTheMarketHouseRepo,
        file_repo: PCRUDRepository[File],
        external_file_dir: PExternalDataDirectory,
        agent_repo: PCRUDRepository[Agent],
        geocode: PGeocode,
    ) -> None:
        self.on_the_market_search_repository: POnTheMarketHouseRepo = (
            on_the_market_search_repository
        )
        self.file_repo = file_repo
        self.external_file_dir = external_file_dir
        self.agent_repo = agent_repo
        self.geocode = geocode

    def _parse_search_result(self, house: OnTheMarketHouse) -> SearchResult:
        # Get all images for the house
        house_images = list(
            self.file_repo.list(
                model_entity_uuid_ref=house.id.value,
                model_entity_prefix_ref=OnTheMarketHouseId.entity_id_prefix,
            )
        )
        images = [
            URL(
                self.external_file_dir.create_public_url(
                    house_image.storage_path, ttl=datetime.timedelta(days=1)
                )
            )
            for house_image in house_images
        ]

        epc_rating_image = None
        # Get EPC image
        if house.epc_rating_image:
            house_epc_image = self.file_repo.get_by_id(house.epc_rating_image)
            if not house_epc_image:
                logger.error("Could not find EPC image for house", house=house)
            else:
                house_epc_image_url = URL(
                    self.external_file_dir.create_public_url(
                        house_epc_image.storage_path, ttl=datetime.timedelta(days=1)
                    )
                )
                epc_rating_image = house_epc_image_url

        # Get agent
        agent = self.agent_repo.get_by_id(house.agent_id)
        agent_logo_url = None
        if agent and agent.logo:
            agent_logo_file = self.file_repo.get_by_id(agent.logo)
            agent_logo_url = (
                URL(
                    self.external_file_dir.create_public_url(
                        agent_logo_file.storage_path, ttl=datetime.timedelta(days=1)
                    )
                )
                if agent_logo_file
                else None
            )
        else:
            logger.error("Could not find logo for agent", agent=agent)

        return SearchResult(
            house=house,
            images=images,
            epc_rating_image=epc_rating_image,
            floorplan_image=None,
            agent=agent,
            agent_logo=agent_logo_url,
        )

    def get_list(self, limit: int) -> list[SearchResult]:
        results = list(self.on_the_market_search_repository.list(limit=limit))  # type: ignore

        search_results: list[SearchResult] = []

        search_results.extend(self._parse_search_result(house) for house in results)

        return search_results

    def search(self, search_query: SearchSchema) -> list[SearchResult]:
        # Try to geocode and get the location
        location = self.geocode.get_location(search_query.query)

        results = list(
            self.on_the_market_search_repository.search(
                query=search_query.query if not location else None,
                location=location,
                min_price=search_query.min_price,
                max_price=search_query.max_price,
                min_bedrooms=search_query.min_bedrooms,
                max_bedrooms=search_query.max_bedrooms,
                epc_rating=search_query.epc_rating,
                hold_type=search_query.hold_type,
                sort_by=search_query.sort_by,
                transaction_type=search_query.transaction_type,
                radius=search_query.radius or 0.1,
                live=True,
            )
        )

        search_results: list[SearchResult] = []

        search_results.extend(self._parse_search_result(house) for house in results)

        return search_results

    def get(self, on_the_house_id: OnTheMarketHouseId) -> SearchResult | None:
        house = self.on_the_market_search_repository.get_by_id(on_the_house_id)  # type: ignore
        if not house:
            return None
        return self._parse_search_result(house)
