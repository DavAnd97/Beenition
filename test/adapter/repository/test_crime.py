import typing as t

import hamcrest as hc

from src.adapter.repository import crime as crime_repository
from src.domain import crime as crime_domain
from test.factory.crime import CrimeFactory


def test__create__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore

    # Act
    created_crime: crime_domain.Crime = crime_repo.create(crime)

    # Assert
    get_crime: crime_domain.Crime | None = crime_repo.get_by_id(created_crime.id)
    hc.assert_that(created_crime.id, hc.not_(hc.none()))
    hc.assert_that(created_crime, hc.equal_to(crime))
    hc.assert_that(get_crime, hc.equal_to(crime))


def test__get_by_id__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore
    created_crime = crime_repo.create(crime)

    # Act
    get_crime: crime_domain.Crime | None = crime_repo.get_by_id(created_crime.id)

    # Assert
    hc.assert_that(get_crime, hc.equal_to(crime))


def test__update__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore
    created_crime: crime_domain.Crime = crime_repo.create(crime)
    updated_crime: crime_domain.Crime = created_crime.model_copy(
        update={"crime_type": crime_domain.CrimeType.ROBBERY}
    )

    # Act
    result: crime_domain.Crime = crime_repo.update(updated_crime)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_crime.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_crime.id, hc.equal_to(updated_crime.id))


def test__list__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore
    created_crime: crime_domain.Crime = crime_repo.create(crime)
    another_crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore
    another_created_crime: crime_domain.Crime = crime_repo.create(another_crime)
    random_crime: crime_domain.Crime = CrimeFactory.create()  # type: ignore

    # Act
    crimes: t.Iterator[crime_domain.Crime] = crime_repo.list()

    # Assert
    hc.assert_that(crimes, hc.has_items(created_crime, another_created_crime))  # type: ignore
    hc.assert_that(crimes, hc.not_(hc.has_item(random_crime)))  # type: ignore


def test__get__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crime = CrimeFactory.create()  # type: ignore
    created_crime = crime_repo.create(crime)

    # Act
    get_crime: crime_domain.Crime | None = crime_repo.get(crime_type=created_crime.crime_type)

    # Assert
    hc.assert_that(get_crime, hc.equal_to(crime))


def test__upsert_many__success(crime_repo: crime_repository.CrimeRepository) -> None:
    # Arrange
    crimes = CrimeFactory.create_batch(10)  # type: ignore
    hc.assert_that(len(list(crime_repo.list())), hc.equal_to(0))
    # Save the crimes
    crime_repo.create_many(crimes)
    hc.assert_that(len(list(crime_repo.list())), hc.equal_to(10))
    # Update the crime
    crimes = [
        crime.model_copy(update={"crime_type": crime_domain.CrimeType.ROBBERY}) for crime in crimes
    ]
    # Create more crimes
    more_crimes = CrimeFactory.create_batch(10)  # type: ignore
    # All crimes
    all_crimes = [*more_crimes, *crimes]
    hc.assert_that(len(list(crime_repo.list())), hc.equal_to(10))

    # Act
    crime_repo.upsert_many(all_crimes)

    # Assert
    hc.assert_that(len(list(crime_repo.list())), hc.equal_to(20))

    for db_crime in [
        crime.model_dump(exclude={"version", "updated_at"}) for crime in crime_repo.list()
    ]:
        hc.assert_that(
            db_crime,
            hc.is_in([crime.model_dump(exclude={"version", "updated_at"}) for crime in all_crimes]),
        )
