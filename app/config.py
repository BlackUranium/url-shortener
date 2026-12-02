from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="SHORTENER_", extra="ignore"
    )

    app_name: str = "URL Shortener API"
    base_url: str = "http://localhost:8000"
    database_url: str = "sqlite:///./shortener.db"
    default_slug_length: int = 6


@lru_cache
def get_settings() -> Settings:
    return Settings()
