import pathlib
from collections.abc import Generator

import pytest
from hamcrest import assert_that, equal_to
from sqlalchemy import orm as sa_orm

from src.adapter.repository import crime as crime_repository
from src.adapter.repository import epc as epc_repository
from src.adapter.repository import house as house_repository
from src.adapter.repository import location as location_repository
from src.adapter.repository import school as school_repository
from src.adapter.repository.db_model import base
from src.adapter.session.postgresql_session_manager import PostgreSQLSessionManager
from src.common.config import config
from src.domain import house as house_domain
from src.domain import location as location_domain
from test.factory.house import HouseFactory, HouseTransactionFactory
from test.factory.location import BuildingFactory


@pytest.fixture
def db() -> Generator[sa_orm.Session, None, None]:
    psql_session_manager = PostgreSQLSessionManager(db_url=config.DB_CONFIG.sqlalchemy_url)
    if not psql_session_manager.engine.url.database:
        raise ValueError("Database name is empty.")
    # Check that the db name ends with _test
    if not psql_session_manager.engine.url.database.endswith("_test"):
        raise ValueError(
            "Database name should end with _test to avoid accidental deletion of data."
        )

    session = psql_session_manager.get_session()
    # Drop all data from the database
    with session.begin():
        for table in reversed(base.Base.metadata.sorted_tables):
            session.execute(table.delete())
        session.commit()

    yield session
    assert_that(session.in_transaction(), equal_to(False))
    psql_session_manager.close_session()


@pytest.fixture
def test_data_path() -> pathlib.Path:
    return pathlib.Path(__file__).parent / "test_data"


@pytest.fixture
def house_repo(db: sa_orm.Session) -> house_repository.HouseRepository:
    return house_repository.HouseRepository(db)


@pytest.fixture
def building_repo(db: sa_orm.Session) -> location_repository.BuildingRepository:
    return location_repository.BuildingRepository(db)


@pytest.fixture
def house_transaction_repo(db: sa_orm.Session) -> house_repository.HouseTransactionRepository:
    return house_repository.HouseTransactionRepository(db)


@pytest.fixture
def saved_building(
    building_repo: location_repository.BuildingRepository,
) -> location_domain.Building:
    building = BuildingFactory.create()
    return building_repo.create(building)


@pytest.fixture
def saved_house(
    house_repo: house_repository.HouseRepository, saved_building: location_domain.Building
) -> house_domain.House:
    house = HouseFactory.create(building_id=saved_building.id)
    return house_repo.create(house)


@pytest.fixture
def saved_house_transaction(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> house_domain.HouseTransaction:
    house_transaction = HouseTransactionFactory.create(house_id=saved_house.id)
    return house_transaction_repo.create(house_transaction)


@pytest.fixture
def epc_repo(db: sa_orm.Session) -> epc_repository.EpcRepository:
    return epc_repository.EpcRepository(db)


@pytest.fixture
def school_repo(db: sa_orm.Session) -> school_repository.SchoolRepository:
    return school_repository.SchoolRepository(db)


@pytest.fixture
def school_rating_repo(db: sa_orm.Session) -> school_repository.SchoolRatingRepository:
    return school_repository.SchoolRatingRepository(db)


@pytest.fixture
def crime_repo(db: sa_orm.Session) -> crime_repository.CrimeRepository:
    return crime_repository.CrimeRepository(db)
