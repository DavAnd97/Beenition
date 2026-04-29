import base64
import io
import pathlib

import openai
import pydantic
from PIL import Image

from src.usecase.protocol.etl.extract_llm import PExtractLLM


class OpenAILLM(PExtractLLM):
    MAX_TOKENS = 2048
    IMAGE_MAX_SIZE = (512, 512)

    def __init__(self, api_key: str, host: str, model: str | None = None) -> None:
        self._client: openai.Client | None = None
        self.host = host
        self.api_key = api_key
        self._model = model

    @property
    def model(self) -> str:
        if self._model is None:
            # Get the default model
            models = self.client.models.list()
            model = models.data[0].id
            self._model = model
        return self._model

    @property
    def client(self) -> openai.Client:
        if self._client is None:
            self._client = openai.Client(api_key=self.api_key, base_url=self.host)
        return self._client

    def _wrap_image(self, image: pathlib.Path) -> dict[str, str]:
        with image.open("rb") as f:
            opened_image = Image.open(f).convert("RGB")
            opened_image.thumbnail(self.IMAGE_MAX_SIZE)
            buffered = io.BytesIO()
            opened_image.save(buffered, format="JPEG")
            return {  # type: ignore
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,"
                    f"{base64.b64encode(buffered.getvalue()).decode()}"
                },
            }

    def _wrap_user_message(self, user_message: str) -> dict[str, str]:
        return {"type": "text", "text": f"{user_message}"}

    def prompt(
        self, system_message: str, user_message: str, images: list[pathlib.Path]
    ) -> str | None:
        image_content = [self._wrap_image(image) for image in images]

        user_message_openai = self._wrap_user_message(user_message)

        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=self.MAX_TOKENS,
            messages=[
                {"role": "system", "content": [{"type": "text", "text": system_message}]},
                {"role": "user", "content": [user_message_openai, *image_content]},  # type: ignore
            ],
        )

        return response.choices[0].message.content

    def prompt_to_pydantic(
        self,
        user_message: str | None,
        images: list[pathlib.Path],
        pydantic_model_type: type[pydantic.BaseModel],
    ) -> pydantic.BaseModel | None:
        image_content = [self._wrap_image(image) for image in images]

        text_content = []
        if user_message:
            text_content.append(self._wrap_user_message(user_message))

        response = self.client.chat.completions.create(  # type: ignore
            model=self.model,
            max_tokens=self.MAX_TOKENS,
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": pydantic_model_type.__name__,
                        "description": f"Converts to {pydantic_model_type.__name__}",
                        "parameters": pydantic_model_type.model_json_schema(),
                    },
                }
            ],
            messages=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Use the tool to convert to {pydantic_model_type.__name__}"
                            f". Do not guess, if you are unsure, "
                            f"set the attribute to the default value.",
                        }
                    ],
                },
                {"role": "user", "content": [*text_content, *image_content]},  # type: ignore
            ],
        )

        # Check if tool output is available
        try:
            if json_arguments := response.choices[0].message.tool_calls[0].function.arguments:  # type: ignore
                return pydantic_model_type.model_validate_json(json_arguments)
        except (IndexError, AttributeError):
            return None


if __name__ == "__main__":
    openai_api_key = "a"
    openai_api_base = "http://10.243.1.1:8000/v1"

    open_ai = OpenAILLM(api_key=openai_api_key, host=openai_api_base)
