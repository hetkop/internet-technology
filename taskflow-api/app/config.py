"""Configuration read once when the application starts."""

from typing import Annotated, Literal

from pydantic import BeforeValidator
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


def normalized_level(value: object) -> object:
    return value.upper().strip() if isinstance(value, str) else value


class Environment(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", env_file=".env")

    database_url: str = "postgresql+psycopg2://taskflow:taskflow@db:5432/taskflow"
    log_level: Annotated[LogLevel, BeforeValidator(normalized_level)] = "INFO"


settings = Environment()
