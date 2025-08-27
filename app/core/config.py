# app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str = "supersecretkey"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Settings for Brand Logo Storage
    BRAND_LOGO_STORAGE_DIR: str = "/var/www/my_app/static/brands/logos"
    STATIC_URL_PREFIX: str = "/static"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",  # or "forbid" if you want strict validation
    )


@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
