import pathlib
import typing as t

import pydantic

BaseModel = t.TypeVar("BaseModel", bound=pydantic.BaseModel)


class PExtractLLM(t.Protocol):
    def prompt(
        self, system_message: str, user_message: str, images: list[pathlib.Path]
    ) -> str | None: ...
    def prompt_to_pydantic(
        self,
        user_message: str | None,
        images: list[pathlib.Path],
        pydantic_model_type: type[pydantic.BaseModel],
    ) -> BaseModel | None: ...
