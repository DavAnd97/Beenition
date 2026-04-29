import hamcrest as hc

from src.adapter.repository import school as school_repository
from src.domain import location as location_domain
from test.factory.school import SchoolFactory, SchoolRatingFactory


def test_create_school_success(
    school_repo: school_repository.SchoolRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore

    # Act
    created_school = school_repo.create(school)

    # Assert
    get_school = school_repo.get_by_id(created_school.id)
    hc.assert_that(created_school.id, hc.not_(hc.none()))
    hc.assert_that(created_school, hc.equal_to(school))
    hc.assert_that(get_school, hc.equal_to(school))


def test_update_school_success(
    school_repo: school_repository.SchoolRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)
    updated_school = created_school.model_copy(update={"name": "new_name"})

    # Act
    result = school_repo.update(updated_school)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_school.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_school.id, hc.equal_to(updated_school.id))


def test_list_schools_success(
    school_repo: school_repository.SchoolRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    school1 = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    school2 = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    school_repo.create(school1)
    school_repo.create(school2)

    # Act
    schools = list(school_repo.list())

    # Assert
    hc.assert_that(schools, hc.has_items(school1, school2))


def test_get_school_by_id_success(
    school_repo: school_repository.SchoolRepository, saved_building: location_domain.Building
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)

    # Act
    get_school = school_repo.get_by_id(created_school.id)

    # Assert
    hc.assert_that(get_school, hc.equal_to(school))


def test_create_school_rating_success(
    school_repo: school_repository.SchoolRepository,
    school_rating_repo: school_repository.SchoolRatingRepository,
    saved_building: location_domain.Building,
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)
    school_rating = SchoolRatingFactory.create(school_id=created_school.id)  # type: ignore

    # Act
    created_school_rating = school_rating_repo.create(school_rating)

    # Assert
    get_school_rating = school_rating_repo.get_by_id(created_school_rating.id)
    hc.assert_that(created_school_rating.id, hc.not_(hc.none()))
    hc.assert_that(created_school_rating, hc.equal_to(school_rating))
    hc.assert_that(get_school_rating, hc.equal_to(school_rating))


def test_update_school_rating_success(
    school_repo: school_repository.SchoolRepository,
    school_rating_repo: school_repository.SchoolRatingRepository,
    saved_building: location_domain.Building,
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)
    school_rating = SchoolRatingFactory.create(school_id=created_school.id)  # type: ignore
    created_school_rating = school_rating_repo.create(school_rating)
    updated_school_rating = created_school_rating.model_copy(update={"rating": "Good"})

    # Act
    result = school_rating_repo.update(updated_school_rating)

    # Assert
    hc.assert_that(
        result.model_dump(exclude={"version", "updated_at"}),
        hc.equal_to(updated_school_rating.model_dump(exclude={"version", "updated_at"})),
    )
    hc.assert_that(created_school_rating.id, hc.equal_to(updated_school_rating.id))


def test_list_school_ratings_success(
    school_repo: school_repository.SchoolRepository,
    school_rating_repo: school_repository.SchoolRatingRepository,
    saved_building: location_domain.Building,
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)
    school_rating1 = SchoolRatingFactory.create(school_id=created_school.id)  # type: ignore
    school_rating2 = SchoolRatingFactory.create(school_id=created_school.id)  # type: ignore
    school_rating_repo.create(school_rating1)
    school_rating_repo.create(school_rating2)

    # Act
    school_ratings = list(school_rating_repo.list())

    # Assert
    hc.assert_that(school_ratings, hc.has_items(school_rating1, school_rating2))


def test_get_school_rating_by_id_success(
    school_repo: school_repository.SchoolRepository,
    school_rating_repo: school_repository.SchoolRatingRepository,
    saved_building: location_domain.Building,
) -> None:
    # Arrange
    school = SchoolFactory.create(building_id=saved_building.id)  # type: ignore
    created_school = school_repo.create(school)
    school_rating = SchoolRatingFactory.create(school_id=created_school.id)  # type: ignore
    created_school_rating = school_rating_repo.create(school_rating)

    # Act
    get_school_rating = school_rating_repo.get_by_id(created_school_rating.id)

    # Assert
    hc.assert_that(get_school_rating, hc.equal_to(school_rating))
