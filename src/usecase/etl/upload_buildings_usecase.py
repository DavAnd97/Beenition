import datetime

from loguru import logger
from tqdm import tqdm

from src.domain.etl import ETLJob
from src.domain.location import Building
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.building_fetcher import PBuildingFetcher
from src.usecase.protocol.repo.entity import PBatchCRUDRepository, PCRUDRepository


class UploadBuildingsUsecase(BaseETLUseCase):
    etl_job_name = "upload_buildings"
    MAX_BATCH_SIZE = 100_000
    skip_time = datetime.timedelta(days=30)

    def __init__(
        self,
        building_repo: PBatchCRUDRepository[Building],
        etl_job_repo: PCRUDRepository[ETLJob],
        building_fetcher: PBuildingFetcher,
    ) -> None:
        self._building_repo = building_repo
        self.building_fetcher = building_fetcher
        super().__init__(etl_job_repo)

    def upload_latest_buildings(self) -> None:
        batch = {}
        for building in tqdm(self.building_fetcher.get_buildings()):
            # We only support buildings with registration number at the moment
            if not building.registration_number:
                logger.warning(
                    "Building does not have a registration number."
                    " We will skip this building for now",
                    building=building,
                )
                continue
            batch[building.id.value] = building
            if len(batch.values()) >= self.MAX_BATCH_SIZE:
                self._building_repo.upsert_many(batch.values())
                batch.clear()
        if len(batch.values()) > 0:
            self._building_repo.upsert_many(batch.values())
