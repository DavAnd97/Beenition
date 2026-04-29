import datetime
import typing as t

from loguru import logger

from src.domain.etl import ETLJob, ETLJobId, ETLStatus
from src.usecase.protocol.repo.entity import PCRUDRepository


class BaseETLUseCase:
    etl_job_name: t.ClassVar[str]
    skip_time: datetime.timedelta = datetime.timedelta(days=2)

    def __init__(
        self,
        etl_job_repo: PCRUDRepository[ETLJob],
    ) -> None:
        self._etl_job_repo = etl_job_repo

    def create_etl_job(self, **metadata: str) -> ETLJob:
        etl_job = ETLJob(
            id=ETLJobId.new(), name=self.etl_job_name, metadata=metadata, status=ETLStatus.CREATED
        )
        etl_job = self._etl_job_repo.create(etl_job)
        logger.info(f"ETL Job created: {etl_job}")
        return etl_job

    def skip_job(self, **metadata: str) -> bool:
        # If the ELT Job has been completed recently, withing 48 hours, we will skip it
        jobs = list(
            self._etl_job_repo.list(
                name=self.etl_job_name, status=ETLStatus.SUCCESS, etl_metadata=metadata
            )
        )
        if len(jobs) == 0:
            return False
        # Sort the jobs by updated_at
        jobs.sort(key=lambda x: x.updated_at)

        last_job = jobs[-1]
        if last_job.updated_at + self.skip_time > datetime.datetime.now(
            tz=last_job.updated_at.tzinfo
        ):
            logger.info(f"Skipping ETL Job: {self.etl_job_name}")
            return True
        return False

    def start_etl_job(self, etl_job: ETLJob) -> ETLJob:
        started_etl_job = etl_job.running()
        started_etl_job = self._etl_job_repo.update(started_etl_job)
        logger.info(f"ETL Job started: {etl_job}")
        return started_etl_job

    def fail_etl_job(self, etl_job: ETLJob) -> ETLJob:
        failed_etl_job = etl_job.fail()
        etl_job = self._etl_job_repo.update(etl_job)
        logger.info(f"ETL Job failed: {etl_job}")
        return failed_etl_job

    def complete_etl_job(self, etl_job: ETLJob) -> ETLJob:
        completed_etl_job = etl_job.complete()
        etl_job = self._etl_job_repo.update(completed_etl_job)
        logger.info(f"ETL Job completed: {etl_job}")
        return completed_etl_job
