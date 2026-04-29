import hamcrest
import pytest

import src.domain.location as location_domain
from src.domain import exception


def test__valid_location__success() -> None:
    # act & arrange
    location = location_domain.Location(latitude=51.5149, longitude=-0.1443)

    # assert
    hamcrest.assert_that(location.latitude, hamcrest.equal_to(51.5149))
    hamcrest.assert_that(location.longitude, hamcrest.equal_to(-0.1443))


def test__invalid_location__failure() -> None:
    # act & arrange & assert
    with pytest.raises(exception.LocationError):
        location_domain.Location(latitude=91, longitude=-0.1443)


def test__valid_polygon__success() -> None:
    # act & arrange
    # Make a square polygon
    polygon = location_domain.Polygon(
        locations=[
            location_domain.Location(latitude=0, longitude=0),
            location_domain.Location(latitude=0, longitude=1),
            location_domain.Location(latitude=1, longitude=1),
            location_domain.Location(latitude=1, longitude=0),
            location_domain.Location(latitude=0, longitude=0),
        ]
    )

    # assert
    hamcrest.assert_that(len(polygon.locations), hamcrest.equal_to(5))


def test__invalid_polygon_intersection__failure() -> None:
    # act & arrange & assert
    with pytest.raises(exception.InvalidPolygonError):
        location_domain.Polygon(
            locations=[
                location_domain.Location(latitude=0, longitude=0),
                location_domain.Location(latitude=0, longitude=1),
                location_domain.Location(latitude=1, longitude=1),
                location_domain.Location(latitude=1, longitude=0),
                location_domain.Location(latitude=0, longitude=-1),
            ],
        )


def test__invalid_polygon_not_closed__failure() -> None:
    # act & arrange & assert
    with pytest.raises(exception.InvalidPolygonError):
        location_domain.Polygon(
            locations=[
                location_domain.Location(latitude=0, longitude=0),
                location_domain.Location(latitude=0, longitude=1),
                location_domain.Location(latitude=1, longitude=1),
                location_domain.Location(latitude=1, longitude=0),
            ],
        )


def test__invalid_polygon_not_polygon__failure() -> None:
    # act & arrange & assert
    with pytest.raises(exception.InvalidPolygonError):
        location_domain.Polygon(
            locations=[
                location_domain.Location(latitude=0, longitude=0),
                location_domain.Location(latitude=0, longitude=1),
            ],
        )

    with pytest.raises(exception.InvalidPolygonError):
        location_domain.Polygon(
            locations=[
                location_domain.Location(latitude=0, longitude=0),
            ],
        )


def test__valid_negative_polygon__success() -> None:
    # act & arrange
    # Make a square polygon
    polygon = location_domain.Polygon(
        locations=[
            location_domain.Location(latitude=0, longitude=0),
            location_domain.Location(latitude=0, longitude=-1),
            location_domain.Location(latitude=-1, longitude=-1),
            location_domain.Location(latitude=-1, longitude=0),
            location_domain.Location(latitude=0, longitude=0),
        ]
    )

    # assert
    hamcrest.assert_that(len(polygon.locations), hamcrest.equal_to(5))
