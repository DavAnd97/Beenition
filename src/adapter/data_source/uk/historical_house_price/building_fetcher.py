import typing as t

from loguru import logger

from src.adapter.data_source.uk.historical_house_price.historical_house_price_match_uprn import (
    HistoricHousePriceMatchUPRN,
)
from src.domain import location as location_domain
from src.usecase.protocol.etl.building_fetcher import PBuildingFetcher


class HistoricHousePriceBuildingFetcher(PBuildingFetcher):
    COUNTRY = location_domain.Country.GB

    def __init__(self, historic_house_price_match_uprn: HistoricHousePriceMatchUPRN) -> None:
        self._historic_house_price_match_uprn = historic_house_price_match_uprn

    def get_buildings(self) -> t.Iterator[location_domain.Building]:
        for (
            price_match
        ) in self._historic_house_price_match_uprn.get_historical_price_match_with_uprn():
            if price_match.uprn:
                register_number = str(int(float(price_match.uprn)))
                # We can get local authority from the epc schema
                yield location_domain.Building(
                    id=location_domain.BuildingId.build(register_number),
                    registration_number=register_number,
                    address=location_domain.Address(
                        house_number=price_match.paon,
                        street=price_match.street,
                        town_city=price_match.town_city,
                        postcode=price_match.postcode,
                        country=self.COUNTRY,
                        county=price_match.county,
                    ),
                )
            else:
                logger.warning(
                    "Price Match does not have a registration number."
                    " We will skip this building for now",
                    price_match=price_match,
                )
