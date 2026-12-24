"""Application configuration and structured logging setup for AttritionIQ."""

import logging
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-backed application settings."""

    APP_NAME: str = "AttritionIQ"
    APP_ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./attritioniq.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    MODEL_VERSION: str = "1.0.0"
    MAX_UPLOAD_SIZE_MB: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()


def configure_logging() -> logging.Logger:
    """Configure structured application logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return logging.getLogger("attritioniq")


logger = configure_logging()
BACKEND_DIR = Path(__file__).resolve().parents[1]
