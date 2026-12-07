from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

RESERVED_SLUGS = {
    "api",
    "dashboard",
    "health",
    "docs",
    "redoc",
    "openapi.json",
    "favicon.ico",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SHORTENER_", extra="ignore")

    app_name: str = "URL Shortener API"
    base_url: str = "http://localhost:8000"
    database_url: str = "sqlite:///./shortener.db"
    default_slug_length: int = 6
    api_key: str = ""
    session_secret: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
