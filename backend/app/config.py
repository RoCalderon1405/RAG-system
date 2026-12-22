from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    # Later files win: backend/.env overrides the repo-root .env.
    model_config = SettingsConfigDict(
        env_file=(BACKEND_DIR.parent / ".env", BACKEND_DIR / ".env"),
        extra="ignore",
    )

    app_name: str = "RAG System"
    environment: Literal["local", "ci", "production"] = "local"


@lru_cache
def get_settings() -> Settings:
    return Settings()
