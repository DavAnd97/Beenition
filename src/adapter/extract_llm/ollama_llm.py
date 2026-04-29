import json
import pathlib
import typing as t

import ollama

from src.common.config import config
from src.usecase.protocol.etl.extract_llm import PExtractLLM


class VisionLLM(PExtractLLM):
    MODEL_NAME = "minicpm-v:8b"

    def __init__(
        self, host: str = config.LLAVA_CONFIG.HOST, port: int = config.LLAVA_CONFIG.PORT
    ) -> None:
        self._client: ollama.Client | None = None
        self.host = host
        self.port = port

    @property
    def client(self) -> ollama.Client:
        if self._client is None:
            self._client = ollama.Client(host=f"http://{self.host}:{self.port}")
        return self._client

    def _convert_img_to_bytes(self, images: list[pathlib.Path]) -> list[bytes]:
        parsed_images = []
        for image in images:
            with pathlib.Path.open(image, "rb") as file:
                parsed_images.append(file.read())
        return parsed_images

    def prompt(
        self, system_message: str, user_message: str, images: list[pathlib.Path] | None = None
    ) -> str:
        return self.client.generate(
            model=self.MODEL_NAME,
            prompt=user_message,
            system=system_message,
            images=self._convert_img_to_bytes(images) if images else [],
            stream=False,
        ).response

    def prompt_to_dict(
        self, system_message: str, user_message: str, images: list[pathlib.Path]
    ) -> dict[str, t.Any]:
        data = self.client.generate(
            model=self.MODEL_NAME,
            prompt=user_message,
            system=system_message,
            images=self._convert_img_to_bytes(images),
            format="json",
            stream=False,
        ).response
        return json.loads(data)
