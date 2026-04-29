import pathlib
import typing as t

import pydantic

from src.domain.house import (
    Agent,
    Currency,
    EPCRating,
    HoldType,
    OnTheMarketHouseHouseTags,
    PaymentDuration,
    TransactionType,
)
from src.domain.location import Address, Location


class GeneratedContent(pydantic.BaseModel):
    generated_description: str | None
    epc_rating: EPCRating | None
    tags: OnTheMarketHouseHouseTags | None


class ScrapedHouse(pydantic.BaseModel):
    images: list[pathlib.Path]
    address: Address
    epc_rating: EPCRating | None
    epc_rating_image: pathlib.Path | None
    floor_plan_image: pathlib.Path | None
    hold_type: HoldType
    description: str | None
    transaction_type: TransactionType
    price: float | None
    price_tbd: bool
    payment_currency: Currency
    payment_duration: PaymentDuration
    bedrooms: int | None
    bathrooms: int | None
    location: Location
    site_url: str
    metadata: dict[str, t.Any]


class PGetScrapedHouse(t.Protocol):
    def get_scraped_house(self) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]: ...


class PGenerateContent(t.Protocol):
    def generate_content(self, scraped_house: ScrapedHouse) -> GeneratedContent: ...
