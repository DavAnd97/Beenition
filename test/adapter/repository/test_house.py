import typing as t
from typing import TYPE_CHECKING

import hamcrest as hc
import pytest

from src.adapter.repository import house as house_repository
from src.adapter.repository import location as location_repository
from src.domain import location as location_domain
from test.factory.house import HouseFactory
from test.factory.location import BuildingFactory

if TYPE_CHECKING:
    from src.domain import house as house_domain


@pytest.fixture
def building(building_repo: location_repository.BuildingRepository) -> location_domain.Building:
    building: location_domain.Building = BuildingFactory.create()
    return building_repo.create(building)


def test__create__success(
    house_repo: house_repository.HouseRepository, building: location_domain.Building
) -> None:
    # Arrange
    house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore

    # Act
    created_house: house_domain.House = house_repo.create(house)

    # Assert
    get_house: house_domain.House | None = house_repo.get_by_id(created_house.id)
    hc.assert_that(created_house.id, hc.not_(hc.none()))
    hc.assert_that(created_house, hc.equal_to(house))
    hc.assert_that(get_house, hc.equal_to(house))


def test__get_by_id__success(
    house_repo: house_repository.HouseRepository, building: location_domain.Building
) -> None:
    # Arrange
    house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore
    created_house = house_repo.create(house)

    # Act
    get_house: house_domain.House | None = house_repo.get_by_id(created_house.id)

    # Assert
    hc.assert_that(get_house, hc.equal_to(house))


def test__update__success(
    house_repo: house_repository.HouseRepository, building: location_domain.Building
) -> None:
    # Arrange
    house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore
    created_house: house_domain.House = house_repo.create(house)
    updated_house: house_domain.House = created_house.model_copy(update={"paon": "new_paon"})

    # Act
    result: house_domain.House = house_repo.update(updated_house)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_house.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_house.id, hc.equal_to(updated_house.id))


def test__list__success(
    house_repo: house_repository.HouseRepository, building: location_domain.Building
) -> None:
    # Arrange
    house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore
    created_house: house_domain.House = house_repo.create(house)
    another_house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore
    another_created_house: house_domain.House = house_repo.create(another_house)
    random_house: house_domain.House = HouseFactory.create(building_id=building.id)  # type: ignore

    # Act
    houses: t.Iterator[house_domain.House] = house_repo.list()

    # Assert
    hc.assert_that(houses, hc.has_items(created_house, another_created_house))  # type: ignore
    hc.assert_that(houses, hc.not_(hc.has_item(random_house)))  # type: ignore


def test__get__success(
    house_repo: house_repository.HouseRepository, building: location_domain.Building
) -> None:
    # Arrange
    house = HouseFactory.create(building_id=building.id)  # type: ignore
    created_house = house_repo.create(house)

    # Act
    get_house: house_domain.House | None = house_repo.get(
        building_id=created_house.building_id.value
    )

    # Assert
    hc.assert_that(get_house, hc.equal_to(house))
