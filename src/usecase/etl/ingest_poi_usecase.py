import datetime
import itertools
import pathlib
import typing as t

import geopandas

from src.domain.etl import ETLJob
from src.domain.poi import POI
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.poi_fetcher import PPOIFetcher
from src.usecase.protocol.repo.entity import PBatchCRUDRepository, PCRUDRepository


class IngestPOIUsecase(BaseETLUseCase):
    etl_job_name = "ingest_poi"
    skip_time = datetime.timedelta(days=30)
    BATCH_SIZE = 100_000

    def __init__(
        self,
        etl_job_repo: PCRUDRepository[ETLJob],
        poi_repo: PBatchCRUDRepository[POI],
        poi_fetcher: PPOIFetcher,
    ) -> None:
        self.poi_repo = poi_repo
        self.poi_fetcher = poi_fetcher
        super().__init__(etl_job_repo)

    def download_poi(self, path: pathlib.Path) -> pathlib.Path:
        return self.poi_fetcher.download_data(path)

    def extract_data(self, path_to_dir: pathlib.Path) -> geopandas.GeoDataFrame:
        return self.poi_fetcher.extract_data(path_to_dir)

    def transform_data(self, df: geopandas.GeoDataFrame) -> t.Iterator[POI]:
        return self.poi_fetcher.transform_data(df)

    def load_data(self, pois: t.Iterator[POI]) -> None:
        batches = itertools.batched(pois, self.BATCH_SIZE)
        for batch in batches:
            # Remove any duplicates by id
            clean_batch = list({poi.id: poi for poi in batch}.values())
            self.poi_repo.upsert_many(clean_batch)
