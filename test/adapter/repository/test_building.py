import hamcrest as hc
import pytest
import sqlalchemy.orm as sa_orm

from src.adapter.repository import location as location_repository
from src.domain import location as location_domain
from test.factory.location import BuildingFactory


@pytest.fixture
def repo(db: sa_orm.Session) -> location_repository.BuildingRepository:
    return location_repository.BuildingRepository(db)


def test__create__success(repo: location_repository.BuildingRepository) -> None:
    # Arrange
    building_repo: location_domain.Building = BuildingFactory.create()  # type: ignore

    # Act
    created_postcode_lookup: location_domain.Building = repo.create(building_repo)

    # Assert
    get_postcode_lookup: location_domain.Building | None = repo.get_by_id(
        created_postcode_lookup.id
    )
    hc.assert_that(created_postcode_lookup.id, hc.not_(hc.none()))
    hc.assert_that(created_postcode_lookup, hc.equal_to(building_repo))
    hc.assert_that(get_postcode_lookup, hc.equal_to(building_repo))


def test__update__success(repo: location_repository.BuildingRepository) -> None:
    # Arrange
    building_repo: location_domain.Building = BuildingFactory.create()  # type: ignore
    created_building: location_domain.Building = repo.create(building_repo)
    updated_building: location_domain.Building = created_building.model_copy(
        update={"location": location_domain.Location(latitude=10.0, longitude=12.0)}
    )

    # Act
    result: location_domain.Building = repo.update(updated_building)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_building.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_building.id, hc.equal_to(updated_building.id))


def test__upsert_many__success(repo: location_repository.BuildingRepository) -> None:
    # Arrange
    buildings: list[location_domain.Building] = BuildingFactory.create_batch(30)  # type: ignore
    repo.create_many(buildings)
    created_buildings: list[location_domain.Building] = list(repo.list())
    new_buildings: list[location_domain.Building] = BuildingFactory.create_batch(30)  # type: ignore
    created_buildings.extend(new_buildings)
    hc.assert_that(len(list(repo.list())), hc.equal_to(30))

    # Act
    updated_buildings: list[location_domain.Building] = [
        building.model_copy(
            update={"location": location_domain.Location(latitude=10.0, longitude=12.0)}
        )
        for building in created_buildings
    ]
    repo.upsert_many(updated_buildings)

    # Assert
    hc.assert_that(len(list(repo.list())), hc.equal_to(60))
    updated_buildings: list[location_domain.Building] = list(repo.list())
    for building in updated_buildings:
        hc.assert_that(building.location.latitude, hc.equal_to(10.0))
        hc.assert_that(building.location.longitude, hc.equal_to(12.0))


def test__upsert_many_with_id__success(repo: location_repository.BuildingRepository) -> None:
    # Arrange
    # Create a building
    building: location_domain.Building = BuildingFactory.create(polygons=None, location=None)  # type: ignore
    repo.upsert_many([building])
    created_building: location_domain.Building = repo.get_by_id(building.id)
    hc.assert_that(created_building.location, hc.none())
    hc.assert_that(created_building.address, hc.is_(building.address))
    hc.assert_that(created_building.polygons, hc.none())
    # Create a building with location and the same id
    building_with_location: location_domain.Building = BuildingFactory.create(
        polygons=None, address=None, id=created_building.id
    )  # type: ignore

    # Act
    repo.upsert_many([building_with_location])

    # Assert
    updated_building: location_domain.Building = repo.get_by_id(created_building.id)
    # We should get a building with location and address and no polygons
    hc.assert_that(updated_building.location, hc.equal_to(building_with_location.location))
    hc.assert_that(updated_building.address, hc.equal_to(building.address))
    hc.assert_that(updated_building.polygons, hc.none())


def test__update_many_allow_none_false__success(
    repo: location_repository.BuildingRepository,
) -> None:
    # Arrange
    # Create a building
    building: location_domain.Building = BuildingFactory.create(polygons=None, location=None)  # type: ignore
    created_building: location_domain.Building = repo.create(building)
    # Create a building with location and the same id
    building_with_location: location_domain.Building = BuildingFactory.create(
        polygons=None, address=None, id=created_building.id
    )  # type: ignore

    # Act
    repo.update_many([building_with_location], allow_none=False)

    # Assert
    updated_building: location_domain.Building = repo.get_by_id(created_building.id)
    # We should get a building with location and address and no polygons
    hc.assert_that(updated_building.location, hc.equal_to(building_with_location.location))
    hc.assert_that(updated_building.address, hc.equal_to(created_building.address))
    hc.assert_that(updated_building.polygons, hc.none())


def test__update_many_allow_none_true__success(
    repo: location_repository.BuildingRepository,
) -> None:
    # Arrange
    # Create a building
    building: location_domain.Building = BuildingFactory.create(polygons=None, location=None)  # type: ignore
    created_building: location_domain.Building = repo.create(building)
    # Create a building with location and the same id
    building_with_location: location_domain.Building = BuildingFactory.create(
        polygons=None, address=None, id=created_building.id
    )  # type: ignore

    # Act
    repo.update_many([building_with_location], allow_none=True)

    # Assert
    updated_building: location_domain.Building = repo.get_by_id(created_building.id)
    # We should get a building with location and no address and no polygons
    hc.assert_that(updated_building.location, hc.equal_to(building_with_location.location))
    hc.assert_that(updated_building.address, hc.none())
    hc.assert_that(updated_building.polygons, hc.none())
