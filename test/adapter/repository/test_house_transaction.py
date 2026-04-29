# pyright: reportUnknownMemberType=false
import typing as t

import hamcrest as hc

from src.adapter.repository import house as house_repository
from src.domain import house as house_domain
from test.factory.house import HouseTransactionFactory


def test__create__success(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> None:
    # Arrange
    house_transaction: house_domain.HouseTransaction = HouseTransactionFactory.create(
        house_id=saved_house.id
    )

    # Act
    created_house_transaction: house_domain.HouseTransaction = house_transaction_repo.create(
        house_transaction
    )

    # Assert
    get_house_transaction: house_domain.HouseTransaction | None = house_transaction_repo.get_by_id(
        created_house_transaction.id
    )
    hc.assert_that(created_house_transaction.id, hc.not_(hc.none()))
    hc.assert_that(created_house_transaction, hc.equal_to(house_transaction))
    hc.assert_that(get_house_transaction, hc.equal_to(house_transaction))


def test__get_by_id__success(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> None:
    # Arrange
    house_tr = HouseTransactionFactory.create(house_id=saved_house.id)  # type: ignore
    created_house = house_transaction_repo.create(house_tr)

    # Act
    get_house_transaction: house_domain.HouseTransaction | None = house_transaction_repo.get_by_id(
        created_house.id
    )

    # Assert
    hc.assert_that(get_house_transaction, hc.equal_to(house_tr))


def test__update__success(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> None:
    # Arrange
    house_transaction: house_domain.HouseTransaction = HouseTransactionFactory.create(  # type: ignore
        house_id=saved_house.id
    )
    created_house_transaction: house_domain.HouseTransaction = house_transaction_repo.create(
        house_transaction
    )  # type: ignore
    updated_house_transaction: house_domain.HouseTransaction = created_house_transaction.model_copy(
        update={"paon": "new_paon"}
    )

    # Act
    result: house_domain.HouseTransaction = house_transaction_repo.update(updated_house_transaction)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_house_transaction.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_house_transaction.id, hc.equal_to(updated_house_transaction.id))


def test__list__success(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> None:
    # Arrange
    house_transaction: house_domain.HouseTransaction = HouseTransactionFactory.create(
        house_id=saved_house.id
    )  # type: ignore
    created_house_transaction: house_domain.HouseTransaction = house_transaction_repo.create(
        house_transaction
    )
    another_house_transaction: house_domain.HouseTransaction = HouseTransactionFactory.create(
        house_id=saved_house.id
    )  # type: ignore
    another_created_house_transaction: house_domain.HouseTransaction = (
        house_transaction_repo.create(another_house_transaction)
    )
    random_house_transaction: house_domain.HouseTransaction = HouseTransactionFactory.create(
        house_id=saved_house.id
    )

    # Act
    houses: t.Iterator[house_domain.HouseTransaction] = house_transaction_repo.list()

    # Assert
    hc.assert_that(
        houses,
        hc.has_items(created_house_transaction, another_created_house_transaction),  # type: ignore
    )
    hc.assert_that(houses, hc.not_(hc.has_item(random_house_transaction)))  # type: ignore


def test__get__success(
    house_transaction_repo: house_repository.HouseTransactionRepository,
    saved_house: house_domain.House,
) -> None:
    # Arrange
    house_transaction = HouseTransactionFactory.create(house_id=saved_house.id)  # type: ignore
    created_house_transaction = house_transaction_repo.create(house_transaction)

    # Act
    get_house_transaction: house_domain.HouseTransaction | None = house_transaction_repo.get(
        price=created_house_transaction.price
    )

    # Assert
    hc.assert_that(get_house_transaction, hc.equal_to(created_house_transaction))
