"""Application configuration helpers."""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralised configuration loaded from environment variables."""

    environment: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="APP_DEBUG")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    database_url: str = Field(default="postgresql://localhost/techerai", alias="DATABASE_URL")
    database_async_url: str = Field(
        default="sqlite+aiosqlite:///./techerai.db",
        alias="DATABASE_ASYNC_URL",
    )
    events_use_database: bool = Field(default=False, alias="EVENTS_USE_DATABASE")
    events_use_nats: bool = Field(default=False, alias="EVENTS_USE_NATS")
    nats_url: str = Field(default="nats://localhost:4222", alias="NATS_URL")
    s3_bucket: str = Field(default="techerai-audio", alias="S3_BUCKET")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance so configuration is loaded once."""

    return Settings()


def reset_settings_cache() -> None:
    """Clear the cached settings (useful for tests)."""

    get_settings.cache_clear()
