import enum
import os
from functools import lru_cache
from pathlib import Path

import sqlalchemy
from dotenv import find_dotenv
from loguru import logger
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Mode(enum.StrEnum):
    LOCAL = enum.auto()
    PROD = enum.auto()
    DEV = enum.auto()
    TEST = enum.auto()


_MODE_TO_ENVFILE = {
    Mode.LOCAL: ".env.local",
    Mode.PROD: ".env",
    Mode.DEV: ".env.dev",
    Mode.TEST: ".env.test",
}

ROOT_PATH = Path(__file__).parent.parent.parent


@lru_cache(maxsize=1)
def get_mode() -> Mode:
    mode = os.getenv("MODE", "local").upper()

    try:
        return Mode[mode]
    except KeyError as e:
        msg = f"Invalid mode: {mode}"
        raise ValueError(msg) from e


@lru_cache(maxsize=1)
def get_dotenv_filename() -> str:
    mode = get_mode()
    filename = _MODE_TO_ENVFILE[mode]
    logger.debug(f"Trying to load config from {filename}")
    return find_dotenv(filename)


class DatabaseConfig(BaseModel):
    HOST: str
    PORT: int
    USER: str
    PASSWORD: str
    DATABASE: str

    @property
    def sqlalchemy_url(self) -> sqlalchemy.URL:
        return sqlalchemy.engine.url.URL.create(
            drivername="postgresql+psycopg2",
            username=self.USER,
            password=self.PASSWORD,
            host=self.HOST,
            port=self.PORT,
            database=self.DATABASE,
            query={"options": "-c search_path=public"},
        )


class CORSConfig(BaseModel):
    ALLOWED_ORIGINS: str

    @property
    def parsed_allowed_origins(self) -> list[str]:
        if not self.ALLOWED_ORIGINS:
            return []
        return self.ALLOWED_ORIGINS.split(";")


class GCSConfig(BaseModel):
    BUCKET_NAME: str = "beenition"
    PROJECT_ID: str = "beenition"


class GCPGeocodeConfig(BaseModel):
    API_KEY: str


class LlavaConfig(BaseModel):
    HOST: str
    PORT: int


class LLMConfig(BaseModel):
    HOST: str
    PORT: int
    API_KEY: str


class Config(BaseSettings):
    MODE: Mode = get_mode()
    DB_CONFIG: DatabaseConfig
    CORS_CONFIG: CORSConfig
    GCS_CONFIG: GCSConfig = GCSConfig()
    LLAVA_CONFIG: LlavaConfig
    LLM_CONFIG: LLMConfig
    GCP_GEOCODE_CONFIG: GCPGeocodeConfig

    class Config:
        env_file = get_dotenv_filename()
        case_sensitive = True
        env_nested_delimiter = "__"
        extra = "ignore"

    @property
    def is_local(self) -> bool:
        return self.MODE == Mode.LOCAL

    @property
    def is_prod(self) -> bool:
        return self.MODE == Mode.PROD

    @property
    def is_dev(self) -> bool:
        return self.MODE == Mode.DEV

    @property
    def is_test(self) -> bool:
        return self.MODE == Mode.TEST


config = Config()  # type: ignore
