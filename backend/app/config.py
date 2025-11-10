"""Application configuration settings."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Parking ANPR Backend"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    database_url: str = "sqlite+aiosqlite:///./data/parking.db"
    echo_sql: bool = False

    redis_url: str = "redis://localhost:6379/0"

    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    report_export_dir: Path = Path("./data/exports")
    model_storage_dir: Path = Path("./data/models")
    media_dir: Path = Path("./data/media")

    sync_remote_url: str | None = None
    sync_api_key: str | None = None

    telemetry_enabled: bool = True

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value: List[str] | str) -> List[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""

    settings = Settings()
    settings.report_export_dir.mkdir(parents=True, exist_ok=True)
    settings.model_storage_dir.mkdir(parents=True, exist_ok=True)
    settings.media_dir.mkdir(parents=True, exist_ok=True)
    return settings
