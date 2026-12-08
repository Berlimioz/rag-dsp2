
from anthropic import AsyncAnthropic

from rag_dsp2.core.config import Settings

LLMClient = AsyncAnthropic

def create_llm_client(settings: Settings) -> LLMClient:
    return AsyncAnthropic(
        api_key = settings.anthropic_api_key.get_secret_value(),
        timeout = settings.llm_timeout_seconds,
        max_retries = settings.llm_max_retries)
