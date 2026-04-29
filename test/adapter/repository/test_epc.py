import typing as t
from typing import TYPE_CHECKING

import hamcrest as hc

from src.adapter.repository import epc as epc_repository
from src.domain import location as location_domain
from test.factory.epc import EPCFactory

if TYPE_CHECKING:
    from src.domain import epc as epc_domain


def test__create__success(
    epc_repo: epc_repository.EpcRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore

    # Act
    created_epc: epc_domain.Epc = epc_repo.create(epc)

    # Assert
    get_epc: epc_domain.Epc | None = epc_repo.get_by_id(created_epc.id)
    hc.assert_that(created_epc.id, hc.not_(hc.none()))
    hc.assert_that(created_epc, hc.equal_to(epc))
    hc.assert_that(get_epc, hc.equal_to(epc))


def test__get_by_id__success(
    epc_repo: epc_repository.EpcRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore
    created_epc = epc_repo.create(epc)

    # Act
    get_epc: epc_domain.Epc | None = epc_repo.get_by_id(created_epc.id)

    # Assert
    hc.assert_that(get_epc, hc.equal_to(epc))


def test__update__success(
    epc_repo: epc_repository.EpcRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore
    created_epc: epc_domain.Epc = epc_repo.create(epc)
    updated_epc: epc_domain.Epc = created_epc.model_copy(
        update={"property_type": "new_property_type"}
    )

    # Act
    result: epc_domain.Epc = epc_repo.update(updated_epc)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_epc.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_epc.id, hc.equal_to(updated_epc.id))


def test__list__success(
    epc_repo: epc_repository.EpcRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore
    created_epc: epc_domain.Epc = epc_repo.create(epc)
    another_epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore
    another_created_epc: epc_domain.Epc = epc_repo.create(another_epc)
    random_epc: epc_domain.Epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore

    # Act
    epcs: t.Iterator[epc_domain.Epc] = epc_repo.list()

    # Assert
    hc.assert_that(epcs, hc.has_items(created_epc, another_created_epc))  # type: ignore
    hc.assert_that(epcs, hc.not_(hc.has_item(random_epc)))  # type: ignore


def test__get__success(
    epc_repo: epc_repository.EpcRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    epc = EPCFactory.create(building_id=saved_building.id)  # type: ignore
    created_epc = epc_repo.create(epc)

    # Act
    get_epc: epc_domain.Epc | None = epc_repo.get(building_id=created_epc.building_id.value)

    # Assert
    hc.assert_that(get_epc, hc.equal_to(epc))
