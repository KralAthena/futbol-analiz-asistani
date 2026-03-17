from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    rapidapi_key: str
    rapidapi_host: str = "free-api-live-football-data.p.rapidapi.com"

    ollama_base_url: Optional[str] = None
    ollama_model: str = "llama3.2"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()

