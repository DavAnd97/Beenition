import pytest
from hamcrest import assert_that, contains_string, equal_to

from src.adapter.http.http_request import HttpRequest
from src.adapter.protocol.http import HttpData
from src.domain.types import URL


@pytest.mark.online
def test__get__success() -> None:
    # arrange
    website: URL = URL("https://www.google.com")

    # act
    response = HttpRequest().get(website)

    # assert
    assert_that(response.status_code, equal_to(200))
    assert_that(response.body, contains_string("Google"))


@pytest.mark.online
def test__get_404__failure() -> None:
    # arrange
    website: URL = URL("https://www.google.com/404")

    # act
    response = HttpRequest().get(website)

    # assert
    assert_that(response.status_code, equal_to(404))
    assert_that(response.body, contains_string("404"))


@pytest.mark.online
def test__get_with_params__success() -> None:
    # arrange
    website: URL = URL("http://www.bing.com/search")
    params = {"q": "python"}

    # act
    response = HttpRequest().get(website, HttpData(params=params))

    # assert
    assert_that(response.status_code, equal_to(200))
    assert_that(response.body, contains_string("python"))


@pytest.mark.online
def test__get_with_headers__success() -> None:
    # arrange
    website: URL = URL("https://httpbin.org/headers")
    headers = {"User-Agent": "python"}

    # act
    response = HttpRequest().get(website, HttpData(headers=headers))

    # assert
    assert_that(response.status_code, equal_to(200))
    assert_that(response.body, contains_string('"User-Agent": "python"'))


@pytest.mark.online
def test__post__success() -> None:
    # arrange
    website: URL = URL("https://httpbin.org/post")
    data = {"key": "value"}

    # act
    response = HttpRequest().post(website, HttpData(data=data))

    # assert
    assert_that(response.status_code, equal_to(200))
    assert_that(response.body, contains_string("value"))


@pytest.mark.online
def test__post_with_headers__success() -> None:
    # arrange
    website: URL = URL("https://httpbin.org/post")
    headers = {"User-Agent": "python"}

    data = {"key": "value"}

    # act
    response = HttpRequest().post(website, HttpData(headers=headers, data=data))

    # assert
    assert_that(response.status_code, equal_to(200))
    assert_that(response.body, contains_string("value"))
    assert_that(response.body, contains_string('"User-Agent": "python"'))
