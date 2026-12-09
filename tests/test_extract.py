"""Tests de l'endpoint POST /v1/extract.

Lancer : uv run pytest -q

Aucun appel réseau : on remplace le client Anthropic et les réglages par
`app.dependency_overrides`, le dictionnaire que FastAPI consulte avant de
résoudre une dépendance.
"""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import anthropic
import httpx2
import pytest
from fastapi.testclient import TestClient

from rag_dsp2.api.deps import get_llm_client
from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.main import app
from rag_dsp2.schemas.transfer import ExtractOut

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

    async def parse(self, **kwargs):
        self.calls += 1
        if self.error is not None:
            raise self.error
        return self.response


class FakeClient:
    def __init__(self, messages):
        self.messages = messages


# ----- My test data -----

@pytest.fixture
def valid_transfer_data():
    # valid transfer - sufficient balance
    return {
        'input': {'beneficiary': 'Dupont Services SAS', 'iban': 'FR0730004012340001234567843', 'amount': Decimal('320.50'), 'due_date': date(2027, 1, 5)},
        'output': {'beneficiary': 'Dupont Services SAS', 'iban': 'FR0730004012340001234567843', 'amount': Decimal('320.50'), 'due_date': date(2027, 1, 5), 'valid': True}
    }


@pytest.fixture
def invalid_transfer_data():
    # invalid transfer - insufficient balance
    return {
        'input': {'beneficiary': 'Atelier Brume SARL', 'iban': 'FR7630006000011234567890189', 'amount': Decimal('1850.00'), 'due_date': date(2026, 12, 19)},
        'output': {'beneficiary': 'Atelier Brume SARL', 'iban': 'FR7630006000011234567890189', 'amount': Decimal('1850.00'), 'due_date': date(2026, 12, 19), 'valid': False, 'invalid_reason': 'Insufficient balance'}
    }

@pytest.fixture(autouse=True)
def clean_overrides():
    """`autouse` = apply to every test without explicit instruction.

    Nothing before the `yield`, therefore nothing happens at test's start ;

    after the `yield`, we clean overrides so that they don't leak on
    following tests.
    """
    yield
    app.dependency_overrides.clear()

# ----- My fake data builders -----

def build_transfer_email(transfer_data):
    return (
        f"Bonjour, merci de bien vouloir procéder au virement de {transfer_data['amount']!s} EUR au profit " \
        f"de {transfer_data['beneficiary']}, IBAN {transfer_data['iban']}, echeance le {transfer_data['due_date']!s}. " \
        "Bien à vous, le service achats."
    )

def build_extract_out(data=None) -> ExtractOut:
    if(data is None): data = {}
    beneficiary = data.get('beneficiary', 'My test beneficiary')
    iban = data.get('iban', 'FR7630002005500000015784552')
    amount = data.get('amount', '100.00')
    due_date = data.get('due_date')
    return ExtractOut(
        beneficiary=beneficiary,
        iban=iban,
        amount=amount,
        due_date=due_date
    )

def build_fake_response(extract_out: ExtractOut) -> SimpleNamespace:
    """An SDK response reducted to the attributes read by the server.

    `SimpleNamespace` = the Ruby `OpenStruct` : named arguments turned
    into attributes.
    """
    return SimpleNamespace(
        parsed_output=extract_out,
        content=[SimpleNamespace(type="text", text=extract_out.model_dump_json())],
        model="claude-opus-5-5",  # present in MODEL_COSTS, therefore valid cost
        stop_reason="end_turn",
        usage=SimpleNamespace(
            input_tokens=600,
            output_tokens=58,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
        ),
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
    return anthropic.InternalServerError(response=httpx2.Response(500, headers={}, request=request), body="", message="Fake internal error message")

def build_fake_quota_error(retry_after="7") -> anthropic.RateLimitError:
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    headers = {"retry-after": retry_after} if(retry_after) else {}
    return anthropic.RateLimitError(
        "slow down",
        response=httpx2.Response(429, headers=headers, request=request),
        body=None,
    )


def build_fake_settings() -> Settings:
    """Test settings : no real key, no .env dependency."""
    return Settings(
        anthropic_api_key="sk-test-not-a-real-key",
        extraction_model="claude-opus-5-5",
        extraction_max_tokens=1024,
    )


def build_test_client(response=None, error=None) -> tuple[TestClient, FakeMessages]:
    """Plugs the fake client in the application and returns stuff to test.

    Returns 2 things: the test HTTP client and the fake `messages` so that
    on can interrogate it after (`.calls`)
    """
    fake_messages = FakeMessages(response=response, error=error)
    app.dependency_overrides[get_llm_client] = lambda: FakeClient(fake_messages)
    app.dependency_overrides[get_settings] = build_fake_settings
    return TestClient(app), fake_messages

# --- My tests --------------------------------------------------------------

def assert_response_transfer_data(response_body, data):
    assert response_body["transfer_order"]["beneficiary"] == data.get('beneficiary')
    assert response_body["transfer_order"]["iban"] == data.get('iban')
    assert response_body["transfer_order"]["amount"] == str(data.get('amount'))
    assert response_body["transfer_order"]["valid"] is data.get('valid')
    assert response_body["transfer_order"]["invalid_reason"] == data.get('invalid_reason')


def test_extract_valid_transfer(valid_transfer_data):
    input_transfer_data = valid_transfer_data['input']
    output_transfer_data = valid_transfer_data['output']
    extract_out = build_extract_out(input_transfer_data)
    client, fake = build_test_client(response=build_fake_response(extract_out))

    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(input_transfer_data)})

    assert response.status_code == 200
    response_body = response.json()

    assert_response_transfer_data(response_body, output_transfer_data)
    assert response_body["fail_reason"] is None
    # Endpoint's cost is known, and linked to a model.
    assert response_body["usage"][0]["model"] == "claude-opus-5-5"
    assert Decimal(response_body["usage"][0]["cost"]) > 0
    assert fake.calls == 1


def test_extract_insufficient_balance_still_200(invalid_transfer_data):
    """Negative feature result: valid input, valid response (even if the response is "this transfer is invalid")."""
    input_transfer_data = invalid_transfer_data['input']
    output_transfer_data = invalid_transfer_data['output']
    invalid_extract_out = build_extract_out(input_transfer_data)
    client, _ = build_test_client(response=build_fake_response(invalid_extract_out))

    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(input_transfer_data)})

    assert response.status_code == 200
    assert_response_transfer_data(response.json(), output_transfer_data)

def test_extract_text_too_short_do_not_cost_any_token(valid_transfer_data):
    valid_extract_out = build_extract_out(valid_transfer_data['input'])
    client, fake = build_test_client(response=build_fake_response(valid_extract_out))

    response = client.post("/v1/extract", json={"raw_text": "trop court"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "string_too_short"
    assert response.json()["detail"][0]["loc"] == ["body", "raw_text"]
    # Test's goal: Pydantic refuses BEFORE any model's call.
    assert fake.calls == 0


def test_extract_timeout_returns_504(valid_transfer_data):
    client, _ = build_test_client(error=build_fake_timeout_error())

    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(valid_transfer_data['input'])})

    assert response.status_code == 504


def test_extract_quota_returns_429_and_relay_retry_after(valid_transfer_data):
    client, _ = build_test_client(error=build_fake_quota_error())

    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(valid_transfer_data['input'])})

    assert response.status_code == 429
    assert response.headers["retry-after"] == "7"

def test_extract_quota_with_no_retry_after_returns_429(valid_transfer_data):
    client, _ = build_test_client(error=build_fake_quota_error(retry_after=None))

    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(valid_transfer_data['input'])})

    assert response.status_code == 429
    assert response.headers.get("retry-after") is None

def test_extract_api_connection_error_returns_502(valid_transfer_data):
    client, _ = build_test_client(error=build_fake_api_connection_error())
    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(valid_transfer_data['input'])})
    assert response.status_code == 502


def test_extract_internal_server_error_returns_502(valid_transfer_data):
    client, _ = build_test_client(error=build_fake_internal_server_error())
    response = client.post("/v1/extract", json={"raw_text": build_transfer_email(valid_transfer_data['input'])})
    assert response.status_code == 502
