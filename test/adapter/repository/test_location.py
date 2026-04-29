from typing import TYPE_CHECKING

import hamcrest as hc
import pytest
import sqlalchemy.orm as sa_orm

from src.adapter.repository import location as location_repository
from test.factory.location import PostcodeLookupFactory

if TYPE_CHECKING:
    from src.domain import location as location_domain


@pytest.fixture
def repo(db: sa_orm.Session) -> location_repository.PostcodeLookupRepository:
    return location_repository.PostcodeLookupRepository(db)


def test__create__success(repo: location_repository.PostcodeLookupRepository) -> None:
    # Arrange
    postcode_lookup: location_domain.PostcodeLookup = PostcodeLookupFactory.create()  # type: ignore

    # Act
    created_postcode_lookup: location_domain.PostcodeLookup = repo.create(postcode_lookup)

    # Assert
    get_postcode_lookup: location_domain.PostcodeLookup | None = repo.get_by_id(
        created_postcode_lookup.id
    )
    hc.assert_that(created_postcode_lookup.id, hc.not_(hc.none()))
    hc.assert_that(created_postcode_lookup, hc.equal_to(postcode_lookup))
    hc.assert_that(get_postcode_lookup, hc.equal_to(postcode_lookup))


def test__update__success(repo: location_repository.PostcodeLookupRepository) -> None:
    # Arrange
    postcode_lookup: location_domain.PostcodeLookup = PostcodeLookupFactory.create()  # type: ignore
    created_postcode_lookup: location_domain.PostcodeLookup = repo.create(postcode_lookup)
    updated_postcode_lookup: location_domain.PostcodeLookup = created_postcode_lookup.model_copy(
        update={"postcode": "new_postcode"}
    )

    # Act
    result: location_domain.PostcodeLookup = repo.update(updated_postcode_lookup)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_postcode_lookup.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_postcode_lookup.id, hc.equal_to(updated_postcode_lookup.id))
