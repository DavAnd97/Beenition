import datetime
import pathlib
import threading
import typing as t
import uuid
from concurrent.futures import ThreadPoolExecutor
from functools import cached_property

from loguru import logger

from src.common.config import config
from src.common.local_file_operation import generate_hash
from src.domain.etl import ETLJob
from src.domain.file import File, FileId, FileType, StorageType
from src.domain.house import Agent, OnTheMarketHouse, OnTheMarketHouseId
from src.domain.types import URI
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.scraped_house import (
    GeneratedContent,
    PGenerateContent,
    PGetScrapedHouse,
    ScrapedHouse,
)
from src.usecase.protocol.external_data_directory import PExternalDataDirectory
from src.usecase.protocol.repo.entity import PCRUDRepository


class IngestHouseUsecase(BaseETLUseCase):
    etl_job_name = "ingest_house_usecase"
    skip_time = datetime.timedelta(days=1)

    FILE_DATA_LOCATION = URI(f"images/{config.MODE}/file_data/")

    def __init__(
        self,
        etl_job_repo: PCRUDRepository[ETLJob],
        on_the_market_house_repo: PCRUDRepository[OnTheMarketHouse],
        file_repo: PCRUDRepository[File],
        agent_repo: PCRUDRepository[Agent],
        get_scraped_house: PGetScrapedHouse,
        external_storage: PExternalDataDirectory,
        generate_content: PGenerateContent,
    ) -> None:
        self.get_scraped_house = get_scraped_house
        self.external_storage = external_storage
        self.agent_repo = agent_repo
        self.on_the_market_house_repo = on_the_market_house_repo
        self.file_repo = file_repo
        self.generate_content = generate_content
        super().__init__(etl_job_repo)

    @cached_property
    def _get_scraped_houses(self) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]:
        return self.get_scraped_house.get_scraped_house()

    def _validate_agent(self, agent: Agent) -> Agent:
        db_agent: Agent | None = self.agent_repo.get(name=agent.name)
        if not db_agent:
            raise RuntimeError("Please first ingest the agent first.")
        return db_agent

    def _process_scraped_house(
        self, scraped_house: ScrapedHouse, agent: Agent, generated_content: GeneratedContent
    ) -> OnTheMarketHouseId:
        # Check if the house already exists
        if existing_house := self.on_the_market_house_repo.get(
            address_searchable=scraped_house.address.to_searchable_string(), agent_id=agent.id.value
        ):
            on_the_market_house = self.on_the_market_house_repo.update(
                OnTheMarketHouse.model_validate(
                    existing_house.model_copy(
                        update={
                            "live": True,
                            "epc_rating_image": None,
                            "floor_plan_image": None,
                            **scraped_house.model_dump(
                                exclude={
                                    "images",
                                    "metadata",
                                    "epc_rating_image",
                                    "floor_plan_image",
                                    "epc_rating",
                                }
                            ),
                            **generated_content.model_dump(),
                        }
                    ).model_dump()
                )
            )
        else:
            # Create a new house
            on_the_market_house = self.on_the_market_house_repo.create(
                OnTheMarketHouse(
                    id=OnTheMarketHouseId.new(),
                    house_id=None,
                    agent_id=agent.id,
                    live=True,
                    epc_rating_image=None,
                    floor_plan_image=None,
                    **scraped_house.model_dump(
                        exclude={
                            "images",
                            "metadata",
                            "epc_rating_image",
                            "floor_plan_image",
                            "epc_rating",
                        }
                    ),
                    **generated_content.model_dump(),
                )
            )

        # EPC Rating Image
        if scraped_house.epc_rating_image:
            file = self._upload_file(
                scraped_house.epc_rating_image,
                on_the_market_house.id.entity_id_prefix,
                on_the_market_house.id.value,
            )
            on_the_market_house = self.on_the_market_house_repo.update(
                on_the_market_house.model_copy(update={"epc_rating_image": file.id})
            )

        # Floor Plan Image
        if scraped_house.floor_plan_image:
            file = self._upload_file(
                scraped_house.floor_plan_image,
                on_the_market_house.id.entity_id_prefix,
                on_the_market_house.id.value,
            )
            on_the_market_house = self.on_the_market_house_repo.update(
                on_the_market_house.model_copy(update={"floor_plan_image": file.id})
            )

        return on_the_market_house.id

    def _upload_file(
        self,
        image_path: pathlib.Path,
        model_entity_prefix_ref: str,
        model_entity_uuid_ref: uuid.UUID,
    ) -> File:
        file_hash = generate_hash(pathlib.Path(image_path))
        file_id = FileId.new()
        file_uri = URI(
            self.FILE_DATA_LOCATION + str(file_id.value) + pathlib.Path(image_path).suffix
        )
        file_uri = self.external_storage.upload_file_or_folder(
            file_path=file_uri, source=image_path
        )

        return self.file_repo.create(
            File(
                id=file_id,
                file_hash=file_hash,
                storage_path=file_uri,
                storage_type=StorageType.GCP,
                file_type=FileType.Image,
                extension=pathlib.Path(image_path).suffix,
                model_entity_prefix_ref=model_entity_prefix_ref,
                model_entity_uuid_ref=model_entity_uuid_ref,
                active=True,
            )
        )

    def _process_house_files(
        self, scraped_house: ScrapedHouse, on_the_market_house_id: OnTheMarketHouseId
    ) -> None:
        db_files = list(
            self.file_repo.list(
                model_entity_prefix_ref=on_the_market_house_id.entity_id_prefix,
                model_entity_uuid_ref=on_the_market_house_id.value,
            )
        )
        local_storage_files = []

        for image_path in scraped_house.images:
            file_hash = generate_hash(pathlib.Path(image_path))

            db_matched_files = [file for file in db_files if file.file_hash == file_hash]

            if len(db_matched_files) > 0:
                logger.info(f"File {image_path} is already in the database.")
                db_file = db_matched_files[0]
                # Check if the file is assigned to the house
                if (
                    db_file.model_entity_uuid_ref == on_the_market_house_id.value
                    and db_file.model_entity_prefix_ref == on_the_market_house_id.entity_id_prefix
                ):
                    continue
                # Create a copy of the file and assign it to the house
                new_file = db_file.model_copy(
                    update={
                        "active": True,
                        "model_entity_uuid_ref": on_the_market_house_id.value,
                        "model_entity_prefix_ref": on_the_market_house_id.entity_id_prefix,
                        "id": FileId.new(),
                    }
                )
                self.file_repo.create(new_file)
                continue

            file = self._upload_file(
                image_path, on_the_market_house_id.entity_id_prefix, on_the_market_house_id.value
            )
            local_storage_files.append(file)

        # Set files not in scraped images as inactive
        active_file_ids = [file.id for file in local_storage_files]
        for file in db_files:
            if file.id not in active_file_ids:
                self.file_repo.update(file.model_copy(update={"active": False}))

    def _deactivate_unused_houses(self, updated_house_ids: list[str], agent: Agent) -> None:
        all_houses = self.on_the_market_house_repo.list(agent_id=agent.id.value, live=True)
        for house in all_houses:
            if house.id not in updated_house_ids:
                self.on_the_market_house_repo.update(house.model_copy(update={"live": False}))

    def _threading_wrapper(
        self, semaphore: threading.Semaphore, scraped_house: ScrapedHouse
    ) -> GeneratedContent:
        with semaphore:
            return self.generate_content.generate_content(scraped_house)

    def process_scraped_houses(self) -> None:
        for (
            agent,
            _file_path,
        ), scraped_houses in self._get_scraped_houses.items():
            updated_house_ids = []
            validated_agent = self._validate_agent(agent)
            semaphore = threading.Semaphore(5)

            with ThreadPoolExecutor() as executor:
                generated_contents_future = [
                    executor.submit(self._threading_wrapper, semaphore, scraped_house)
                    for scraped_house in scraped_houses
                ]
                generated_contents = [future.result() for future in generated_contents_future]

            # Zip the scraped houses with the generated content
            scraped_and_generated = zip(scraped_houses, generated_contents, strict=False)

            for scraped_house, generated_content in scraped_and_generated:
                # Process the house
                house_id = self._process_scraped_house(
                    scraped_house, validated_agent, generated_content
                )
                updated_house_ids.append(house_id)

                # Process associated files
                self._process_house_files(scraped_house, house_id)

            # Deactivate unused houses
            self._deactivate_unused_houses(updated_house_ids, validated_agent)

    def upsert_agents(self) -> None:
        for agent, file_path in self._get_scraped_houses:
            if self.agent_repo.get(name=agent.name):
                continue

            file = self._upload_file(file_path, agent.id.entity_id_prefix, agent.id.value)

            updated_agent = agent.model_copy(update={"logo": file.id})

            self.agent_repo.create(updated_agent)
