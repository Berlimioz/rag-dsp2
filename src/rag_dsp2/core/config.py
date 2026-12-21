from functools import cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: SecretStr
    voyage_api_key: SecretStr
    database_url: str
    voyage_embedding_model: str = "voyage-4"
    rag_answer_max_token: int = 3000
    extraction_model: str = "claude-opus-5-5"
    extraction_max_tokens: int = 1000
    chat_model: str = "claude-sonnet-5"
    chat_max_tokens: int = 500
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 1


@cache
def get_settings() -> Settings:
    return Settings()
