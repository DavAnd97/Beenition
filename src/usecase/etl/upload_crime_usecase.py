import datetime

from src.domain import crime as domain_crime
from src.domain import etl as domain_etl
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.crime_fetcher import PCrimeFetcher
from src.usecase.protocol.repo.entity import PBatchCRUDRepository, PCRUDRepository


class UploadCrimeUsecase(BaseETLUseCase):
    etl_job_name = "upload_crime"
    skip_time = datetime.timedelta(days=30)
    BATCH_SIZE = 100_000

    def __init__(
        self,
        crime_repo: PBatchCRUDRepository[domain_crime.Crime],
        etl_job_repo: PCRUDRepository[domain_etl.ETLJob],
        crime_fetcher: PCrimeFetcher,
    ) -> None:
        self._crime_repo = crime_repo
        self._crime_fetcher = crime_fetcher
        super().__init__(etl_job_repo)

    def upload_crime(self) -> None:
        crimes = []
        for index, crime in enumerate(self._crime_fetcher.get_crimes()):
            # Remove any duplicates by id
            crimes.append(crime)
            if index % self.BATCH_SIZE == 0:
                crimes = list({crime.id: crime for crime in crimes}.values())
                self._crime_repo.upsert_many(crimes)
                crimes = []
        crimes = list({crime.id: crime for crime in crimes}.values())
        self._crime_repo.upsert_many(crimes)
