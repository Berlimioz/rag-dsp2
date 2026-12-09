from functools import cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: SecretStr
    extraction_model: str = "claude-opus-5-5"
    extraction_max_tokens: int = 1000
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 1

@cache
def get_settings() -> Settings:
    return Settings()
