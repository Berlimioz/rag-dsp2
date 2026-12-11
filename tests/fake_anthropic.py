import anthropic
import httpx2
from fastapi.testclient import TestClient

from rag_dsp2.api.deps import get_llm_client
from rag_dsp2.core.config import Settings, get_settings

# ----- My Fake classes ----


class FakeMessages:
    """Reproduces `client.messages` : a `parse` asynchrone method.

    One gives it either a response to sent back, either an error to raise.
    `calls` counts calls : that allows us to prove a test cost no token.
    """

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = 0
        self.last_kwargs = None

    async def parse(self, **kwargs):
        self.calls += 1
        self.last_kwargs = kwargs
        if self.error is not None:
            raise self.error
        return self.response

    async def create(self, **kwargs):
        self.calls += 1
        self.last_kwargs = kwargs
        if self.error is not None:
            raise self.error
        return self.response


class FakeClient:
    def __init__(self, messages):
        self.messages = messages


def build_test_client(
    app, response=None, error=None
) -> tuple[TestClient, FakeMessages]:
    """Plugs the fake client in the application and returns stuff to test.

    Returns 2 things: the test HTTP client and the fake `messages` so that
    on can interrogate it after (`.calls`)
    """
    fake_messages = FakeMessages(response=response, error=error)
    app.dependency_overrides[get_llm_client] = lambda: FakeClient(fake_messages)
    app.dependency_overrides[get_settings] = build_fake_settings
    return TestClient(app), fake_messages


def build_fake_settings() -> Settings:
    """Test settings : no real key, no .env dependency."""
    return Settings(
        anthropic_api_key="sk-test-not-a-real-key",
        extraction_model="claude-opus-5-5",
        extraction_max_tokens=1024,
        chat_model="claude-sonnet-5",
        chat_max_tokens=1000,
    )


def build_fake_timeout_error() -> anthropic.APITimeoutError:
    # SDK uses httpx2, not httpx.
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return anthropic.APITimeoutError(request)


def build_fake_api_connection_error() -> anthropic.APIConnectionError:
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return anthropic.APIConnectionError(request=request)


def build_fake_internal_server_error() -> anthropic.InternalServerError:
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return anthropic.InternalServerError(
        response=httpx2.Response(500, headers={}, request=request),
        body="",
        message="Fake internal error message",
    )


def build_fake_quota_error(retry_after="7") -> anthropic.RateLimitError:
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    headers = {"retry-after": retry_after} if (retry_after) else {}
    return anthropic.RateLimitError(
        "slow down",
        response=httpx2.Response(429, headers=headers, request=request),
        body=None,
    )
