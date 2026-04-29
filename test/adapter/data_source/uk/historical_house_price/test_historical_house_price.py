import hamcrest as hc
import pytest

from src.adapter.data_source.uk.historical_house_price.historic_house_price import (
    HistoricHousePrice,
)
from src.adapter.data_source.uk.historical_house_price.schema import PricePaidData
from src.adapter.http.http_request import HttpRequest
from src.adapter.protocol.http import PHttpClient


@pytest.fixture
def http_provider() -> PHttpClient:
    return HttpRequest()


@pytest.fixture
def historical_house_price(http_provider: PHttpClient) -> HistoricHousePrice:
    return HistoricHousePrice(http_provider=http_provider)


@pytest.mark.slow
@pytest.mark.online
def test__get_historical_house_price__success(
    historical_house_price: HistoricHousePrice,
) -> None:
    # Arrange
    counter = 0
    # Act
    for price_data in historical_house_price.get_price_data():
        counter += 1
        hc.assert_that(type(price_data), hc.is_(type(PricePaidData)))

    # Assert
    hc.assert_that(counter, hc.is_not(0))
