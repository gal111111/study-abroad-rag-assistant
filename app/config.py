from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEMO_DIR = Path(__file__).resolve().parent / "demo"


class Settings(BaseSettings):
    """Runtime configuration for the assistant."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    knowledge_base_path: Path = Field(default=DEMO_DIR / "knowledge_base.md")
    include_pdfs: bool = False
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    request_timeout_seconds: float = 20.0
    chunk_size: int = 850
    chunk_overlap: int = 140


@lru_cache
def get_settings() -> Settings:
    return Settings()
