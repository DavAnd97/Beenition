from typing import TYPE_CHECKING

import hamcrest as hc
import pytest
from sqlalchemy import orm as sa_orm

from src.adapter.repository import etl as etl_repository
from test.factory.etl import ETLFileFactory, ETLJobFactory

if TYPE_CHECKING:
    from src.domain import etl as etl_domain


@pytest.fixture
def job_repo(db: sa_orm.Session) -> etl_repository.ETLJobRepository:
    return etl_repository.ETLJobRepository(db)


@pytest.fixture
def file_repo(db: sa_orm.Session) -> etl_repository.ETLFileRepository:
    return etl_repository.ETLFileRepository(db)


def test_create_etl_job_success(job_repo: etl_repository.ETLJobRepository) -> None:
    # Arrange
    etl_job: etl_domain.ETLJob = ETLJobFactory.create()  # type: ignore

    # Act
    created_etl_job: etl_domain.ETLJob = job_repo.create(etl_job)

    # Assert
    get_etl_job: etl_domain.ETLJob | None = job_repo.get_by_id(created_etl_job.id)
    hc.assert_that(created_etl_job.id, hc.not_(hc.none()))
    hc.assert_that(created_etl_job, hc.equal_to(etl_job))
    hc.assert_that(get_etl_job, hc.equal_to(etl_job))


def test_delete_etl_job_success(job_repo: etl_repository.ETLJobRepository) -> None:
    # Arrange
    etl_job: etl_domain.ETLJob = ETLJobFactory.create()  # type: ignore
    created_etl_job: etl_domain.ETLJob = job_repo.create(etl_job)
    get_etl_job: etl_domain.ETLJob | None = job_repo.get_by_id(created_etl_job.id)
    hc.assert_that(get_etl_job, hc.not_none())

    # Act
    job_repo.delete(created_etl_job.id)

    # Assert
    get_etl_job: etl_domain.ETLJob | None = job_repo.get_by_id(created_etl_job.id)
    hc.assert_that(get_etl_job, hc.none())


def test_update_many_etl_job_success(job_repo: etl_repository.ETLJobRepository) -> None:
    # arrange
    etl_jobs: list[etl_domain.ETLJob] = ETLJobFactory.create_batch(30)  # type: ignore
    job_repo.create_many(etl_jobs)
    created_etl_jobs: list[etl_domain.ETLJob] = list(job_repo.list())
    hc.assert_that(len(created_etl_jobs), hc.equal_to(30))

    # act
    updated_etl_jobs: list[etl_domain.ETLJob] = [
        job.model_copy(update={"name": "new_name"}) for job in created_etl_jobs
    ]
    job_repo.update_many(updated_etl_jobs)

    # assert
    get_etl_jobs: list[etl_domain.ETLJob] = list(job_repo.list())
    hc.assert_that(len(get_etl_jobs), hc.equal_to(30))
    for i in range(30):
        get_etl_job = get_etl_jobs[i]
        # Find the corresponding updated_etl_job
        updated_etl_job = None
        for job in updated_etl_jobs:
            if job.id == get_etl_jobs[i].id:
                updated_etl_job = job
                break
        # Assert that the updated_etl_job is found
        hc.assert_that(updated_etl_job, hc.not_none())

        hc.assert_that(
            get_etl_job.model_dump(exclude={"version", "updated_at"}),
            hc.equal_to(updated_etl_job.model_dump(exclude={"version", "updated_at"})),
        )
        # Assert that the version +1
        hc.assert_that(get_etl_job.version - 1, hc.equal_to(updated_etl_job.version))
        # Assert that the timestamp is updated
        hc.assert_that(
            get_etl_job.updated_at.timestamp(),
            hc.greater_than(updated_etl_job.updated_at.timestamp()),
        )
        hc.assert_that(get_etl_job.id, hc.equal_to(updated_etl_job.id))
        # Check that name is updated
        hc.assert_that(get_etl_job.name, hc.equal_to("new_name"))


def test_create_etl_job_many_success(job_repo: etl_repository.ETLJobRepository) -> None:
    # Arrange
    etl_jobs: list[etl_domain.ETLJob] = ETLJobFactory.create_batch(30)  # type: ignore

    # Act
    job_repo.create_many(etl_jobs)

    # Assert
    get_etl_jobs: list[etl_domain.ETLJob] = list(job_repo.list())
    hc.assert_that(len(get_etl_jobs), hc.equal_to(30))


def test_update_etl_job_success(job_repo: etl_repository.ETLJobRepository) -> None:
    # Arrange
    etl_job: etl_domain.ETLJob = ETLJobFactory.create()  # type: ignore
    created_etl_job: etl_domain.ETLJob = job_repo.create(etl_job)
    updated_etl_job: etl_domain.ETLJob = created_etl_job.model_copy(update={"name": "new_name"})

    # Act
    result: etl_domain.ETLJob = job_repo.update(updated_etl_job)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_etl_job.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_etl_job.id, hc.equal_to(updated_etl_job.id))


def test_create_etl_file_success(
    file_repo: etl_repository.ETLFileRepository, job_repo: etl_repository.ETLJobRepository
) -> None:
    # Arrange
    etl_job: etl_domain.ETLJob = ETLJobFactory.create()  # type: ignore
    created_etl_job: etl_domain.ETLJob = job_repo.create(etl_job)
    etl_file: etl_domain.ETLFile = ETLFileFactory.create(etl_job_id=created_etl_job.id)  # type: ignore

    # Act
    created_etl_file: etl_domain.ETLFile = file_repo.create(etl_file)

    # Assert
    get_etl_file: etl_domain.ETLFile | None = file_repo.get_by_id(created_etl_file.id)
    hc.assert_that(created_etl_file.id, hc.not_(hc.none()))
    hc.assert_that(created_etl_file, hc.equal_to(etl_file))
    hc.assert_that(get_etl_file, hc.equal_to(etl_file))


def test_update_etl_file_success(
    file_repo: etl_repository.ETLFileRepository, job_repo: etl_repository.ETLJobRepository
) -> None:
    # Arrange
    etl_job: etl_domain.ETLJob = ETLJobFactory.create()  # type: ignore
    created_etl_job: etl_domain.ETLJob = job_repo.create(etl_job)
    etl_file: etl_domain.ETLFile = ETLFileFactory.create(etl_job_id=created_etl_job.id)  # type: ignore
    created_etl_file: etl_domain.ETLFile = file_repo.create(etl_file)
    updated_etl_file: etl_domain.ETLFile = created_etl_file.model_copy(
        update={"file_name": "new_file_name"}
    )

    # Act
    result: etl_domain.ETLFile = file_repo.update(updated_etl_file)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_etl_file.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_etl_file.id, hc.equal_to(updated_etl_file.id))
