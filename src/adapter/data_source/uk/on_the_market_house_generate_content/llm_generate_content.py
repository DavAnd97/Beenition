import pathlib
from concurrent.futures import ThreadPoolExecutor

import pydantic
from loguru import logger

from src.domain.house import EPCRating, OnTheMarketHouseHouseTags
from src.usecase.protocol.etl.extract_llm import PExtractLLM
from src.usecase.protocol.etl.scraped_house import GeneratedContent, PGenerateContent, ScrapedHouse


class BulletPoint(pydantic.BaseModel):
    feature: str = pydantic.Field(
        description="A single standout feature. "
        "The tone is informative and does not copy word by word from original text."
    )


class Description(pydantic.BaseModel):
    intro: str = pydantic.Field(
        description="This gives the reader a brief overview of the property its highlights. "
        "The tone is informative and does not copy word by word from original text"
    )
    bullet_points: list[BulletPoint] = pydantic.Field(
        description="A bullet point list of the standout features of the property."
        "The tone is informative and does not copy word by word from original text"
    )
    transport: str | None = pydantic.Field(
        default=None,
        description="This is a summary of the transport links near the property."
        "The tone is informative and does not copy word by word from original text",
    )
    other_info: str | None = pydantic.Field(
        default=None,
        description="This is a summary of any other information that is relevant to the property."
        "The tone is informative and does not copy word by word from original text",
    )

    def to_description(self) -> str:
        bullet_points = "".join(
            [f"- {bullet_point.feature} \n" for bullet_point in self.bullet_points]
        )

        return f"{self.intro}\n{bullet_points}\n{self.transport or ''}\n{self.other_info or ''}"


class LLMGenerateContent(PGenerateContent):
    def __init__(self, extract_llm: PExtractLLM) -> None:
        self.extract_llm = extract_llm

    def _extract_epc_ratings(self, path: pathlib.Path | None) -> EPCRating | None:
        try:
            if not path:
                return None
            return self.extract_llm.prompt_to_pydantic(
                images=[path], pydantic_model_type=EPCRating, user_message=None
            )
        except Exception as e:
            logger.debug(f"Error extracting EPC rating: {e}")
        return None

    def _extract_tags(
        self, images: list[pathlib.Path], description: str | None
    ) -> OnTheMarketHouseHouseTags | None:
        try:
            return self.extract_llm.prompt_to_pydantic(
                user_message=description,
                images=images,
                pydantic_model_type=OnTheMarketHouseHouseTags,
            )
        except Exception as e:
            logger.debug(f"Error extracting tags: {e}")
        return None

    def _create_generated_description(
        self, images: list[pathlib.Path], description: str | None
    ) -> str | None:
        try:
            response = self.extract_llm.prompt_to_pydantic(
                user_message=description,
                pydantic_model_type=Description,
                images=images,
            )
            if response:
                return response.to_description()
        except Exception as e:
            logger.debug(f"Error creating generated description: {e}")
        return None

    def generate_content(self, scraped_house: ScrapedHouse) -> GeneratedContent:
        with ThreadPoolExecutor() as executor:
            tags_future = executor.submit(
                self._extract_tags,
                images=scraped_house.images,
                description=scraped_house.description,
            )
            generated_description_future = executor.submit(
                self._create_generated_description,
                images=scraped_house.images,
                description=scraped_house.description,
            )

            if (
                scraped_house.epc_rating
                and scraped_house.epc_rating.current_epc_rating
                and scraped_house.epc_rating.potential_epc_rating
            ):
                epc_rating = scraped_house.epc_rating
            else:
                epc_rating_future = executor.submit(
                    self._extract_epc_ratings, path=scraped_house.epc_rating_image
                )
                epc_rating = epc_rating_future.result()

            tags = tags_future.result()
            generated_description = generated_description_future.result()

        return GeneratedContent(
            generated_description=generated_description, epc_rating=epc_rating, tags=tags
        )
