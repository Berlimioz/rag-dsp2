"""POST endpoint /v1/chat tests

Run : uv run pytest -q

No network call: Anthropic's client and settings replaced with
`app.dependency_overrides`, the dictionary consulted by FastAPI
before solving any dependancy.
"""

import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from conftest import run_async_statement
from fake_anthropic import (
    build_fake_quota_error,
    build_test_client,
)
from sqlalchemy import select

from rag_dsp2.crud.conversations import create_conversation
from rag_dsp2.db.models import Conversation, Message
from rag_dsp2.main import app

# ----- My test data -----


@pytest.fixture
def chat_message():
    return "Hello you, beautiful new world!"


@pytest.fixture
def anthropic_reply():
    return "Hello, you too are beautiful my dear <3"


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


def build_client(response=None, error=None):
    return build_test_client(app, response=response, error=error)


def build_anthropic_usage(**params) -> dict:
    return {
        "input_tokens": params.get("input_tokens") or 60,
        "output_tokens": params.get("output_tokens") or 100,
    }


def build_fake_response(reply: str, usage: dict | None = None) -> SimpleNamespace:
    """An SDK response reducted to the attributes read by the server.

    `SimpleNamespace` = the Ruby `OpenStruct` : named arguments turned
    into attributes.
    """
    usage = build_anthropic_usage(**(usage or {}))
    return SimpleNamespace(
        content=[SimpleNamespace(type="text", text=reply)],
        model="claude-opus-5-5",  # present in MODEL_COSTS, therefore valid cost
        stop_reason="end_turn",
        usage=SimpleNamespace(
            input_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
        ),
    )


# --- My tests --------------------------------------------------------------


def test_chat_without_conversation(db_sessionmaker, chat_message, anthropic_reply):
    client, _fake = build_client(response=build_fake_response(anthropic_reply))
    time_before = datetime.now(UTC)
    response = client.post("/v1/chat", json={"message": chat_message})

    new_conversations = run_async_statement(
        maker=db_sessionmaker,
        statement=select(Conversation).where(Conversation.created_at > time_before),
    )
    new_messages = run_async_statement(
        maker=db_sessionmaker,
        statement=select(Message)
        .where(Message.created_at > time_before)
        .order_by(Message.id),
    )

    assert response.status_code == 200
    assert len(new_conversations) == 1
    assert len(new_messages) == 2
    conversation = new_conversations[0]
    user_message = new_messages[0]
    assistant_message = new_messages[1]

    assert user_message.conversation_id == conversation.id
    assert user_message.role == "user"
    assert user_message.content == chat_message

    assert assistant_message.conversation_id == conversation.id
    assert assistant_message.role == "assistant"
    assert assistant_message.content == anthropic_reply


def test_chat_without_conversation_with_usage(
    db_sessionmaker, chat_message, anthropic_reply
):
    input_tokens = 60
    output_tokens = 200
    client, _fake = build_client(
        response=build_fake_response(
            anthropic_reply,
            usage={"input_tokens": input_tokens, "output_tokens": output_tokens},
        )
    )
    time_before = datetime.now(UTC)
    response = client.post("/v1/chat", json={"message": chat_message})

    new_conversations = run_async_statement(
        maker=db_sessionmaker,
        statement=select(Conversation).where(Conversation.created_at > time_before),
    )
    new_messages = run_async_statement(
        maker=db_sessionmaker,
        statement=select(Message)
        .where(Message.created_at > time_before)
        .order_by(Message.id),
    )

    assert response.status_code == 200
    assert len(new_conversations) == 1
    assert len(new_messages) == 2
    conversation = new_conversations[0]
    user_message = new_messages[0]
    assistant_message = new_messages[1]

    assert user_message.conversation_id == conversation.id
    assert user_message.role == "user"
    assert user_message.content == chat_message
    assert user_message.input_tokens == None
    assert user_message.cost == None

    assert assistant_message.conversation_id == conversation.id
    assert assistant_message.role == "assistant"
    assert assistant_message.content == anthropic_reply
    assert assistant_message.input_tokens == input_tokens
    assert assistant_message.output_tokens == output_tokens
    assert assistant_message.cost is not None

    assert len(response.json()["usage"]) == 1
    usage = response.json()["usage"][0]
    assert usage["input_tokens"] == input_tokens
    assert usage["output_tokens"] == output_tokens
    assert usage["cost"] is not None


def create_conversation_in_db(maker) -> Conversation:
    """Setup data written straight through the CRUD, outside of any request.

    `create_conversation` needs a *session*, not a sessionmaker: the maker is
    a factory, calling it is what opens a session.
    """

    async def run():
        async with maker() as session:
            conversation = await create_conversation(session)
            await session.commit()
            return conversation

    return asyncio.run(run())


def new_rows(maker, time_before) -> tuple[list[Conversation], list[Message]]:
    """Rows written since `time_before` — the delta the request is responsible for.

    Deliberately not the whole table: in real life other data is already there.
    """
    conversations = run_async_statement(
        maker=maker,
        statement=select(Conversation).where(Conversation.created_at > time_before),
    )
    messages = run_async_statement(
        maker=maker,
        statement=select(Message)
        .where(Message.created_at > time_before)
        .order_by(Message.id),
    )
    return conversations, messages


def test_chat_with_conversation(db_sessionmaker, chat_message, anthropic_reply):
    """An existing conversation is reused, not duplicated."""
    conversation = create_conversation_in_db(db_sessionmaker)

    client, _fake = build_client(response=build_fake_response(anthropic_reply))
    time_before = datetime.now(UTC)
    response = client.post(
        "/v1/chat",
        json={"message": chat_message, "conversation_id": str(conversation.id)},
    )

    new_conversations, new_messages = new_rows(db_sessionmaker, time_before)

    assert response.status_code == 200
    assert response.json()["conversation_id"] == str(conversation.id)
    assert len(new_conversations) == 0
    assert len(new_messages) == 2

    user_message, assistant_message = new_messages

    assert user_message.conversation_id == conversation.id
    assert user_message.role == "user"
    assert user_message.content == chat_message

    assert assistant_message.conversation_id == conversation.id
    assert assistant_message.role == "assistant"
    assert assistant_message.content == anthropic_reply


def test_chat_replays_the_history_in_wire_format(db_sessionmaker):
    """The second turn must resend the whole conversation to the API.

    The API reads `messages` as a list of `{"role", "content"}` dicts, and
    nothing else: what is stored is not what goes on the wire.
    """
    question1, answer1 = "question1", "answer1"
    question2, answer2 = "question2", "answer2"

    client, _fake = build_client(response=build_fake_response(answer1))
    first_response = client.post("/v1/chat", json={"message": question1})
    conversation_id = first_response.json()["conversation_id"]

    client, fake = build_client(response=build_fake_response(answer2))
    time_before = datetime.now(UTC)
    second_response = client.post(
        "/v1/chat",
        json={"message": question2, "conversation_id": conversation_id},
    )

    new_conversations, new_messages = new_rows(db_sessionmaker, time_before)

    assert second_response.status_code == 200
    assert second_response.json()["conversation_id"] == conversation_id
    assert len(new_conversations) == 0
    assert len(new_messages) == 2

    assert fake.last_kwargs["messages"] == [
        {"role": "user", "content": question1},
        {"role": "assistant", "content": answer1},
        {"role": "user", "content": question2},
    ]


def test_chat_when_the_api_is_rate_limited(db_sessionmaker, chat_message):
    """A 429 must leave the database untouched: no conversation, no message.

    The conversation is flushed before the API call, so only a rollback of
    the whole request can keep this assertion true.
    """
    client, fake = build_client(error=build_fake_quota_error("7"))
    time_before = datetime.now(UTC)
    response = client.post("/v1/chat", json={"message": chat_message})

    new_conversations, new_messages = new_rows(db_sessionmaker, time_before)

    assert response.status_code == 429
    assert response.headers["retry-after"] == "7"
    assert fake.calls == 1
    assert new_conversations == []
    assert new_messages == []


def test_chat_with_an_unknown_conversation_id(db_sessionmaker, chat_message):
    """An id that matches nothing is a client error, not a server crash."""
    client, fake = build_client(response=build_fake_response("never sent"))
    time_before = datetime.now(UTC)
    response = client.post(
        "/v1/chat",
        json={"message": chat_message, "conversation_id": str(uuid4())},
    )

    new_conversations, new_messages = new_rows(db_sessionmaker, time_before)

    assert response.status_code == 404
    assert fake.calls == 0
    assert new_conversations == []
    assert new_messages == []


def test_chat_with_an_empty_message(db_sessionmaker):
    """Validation happens before anything is spent."""
    client, fake = build_client(response=build_fake_response("never sent"))
    response = client.post("/v1/chat", json={"message": ""})

    assert response.status_code == 422
    assert fake.calls == 0


def test_chat_uses_the_chat_settings(db_sessionmaker, chat_message, anthropic_reply):
    """Chat has its own model and token budget, not the extraction ones."""
    client, fake = build_client(response=build_fake_response(anthropic_reply))
    client.post("/v1/chat", json={"message": chat_message})

    assert fake.last_kwargs["model"] == "claude-sonnet-5"
    assert fake.last_kwargs["max_tokens"] == 1000
