from anthropic.types import Message as AnthropicMessage
from sqlalchemy import UUID, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.db.models import Conversation, Message
from rag_dsp2.llm.costs import response_usage
from rag_dsp2.llm.utils import extract_response_text_content


async def all_conversations(db_session: AsyncSession) -> list[Conversation]:
    stmt = select(Conversation)
    result = await db_session.execute(stmt)
    return list(result.scalars().all())


async def create_conversation(db_session: AsyncSession) -> Conversation:
    conversation = Conversation()
    db_session.add(conversation)
    await db_session.flush()
    return conversation


async def get_conversation(db_session, conversation_id: UUID) -> Conversation | None:
    return await db_session.get(Conversation, conversation_id)


async def create_message(
    db_session: AsyncSession, conversation: Conversation, content: str, role: str
) -> Message:
    message = Message(conversation=conversation, content=content, role=role)
    db_session.add(message)
    await db_session.flush()
    return message


async def create_message_from_anthropic_response(
    db_session: AsyncSession, response: AnthropicMessage, conversation: Conversation
) -> Message:
    usage = response_usage(response)
    params = {
        "conversation": conversation,
        "role": "assistant",
        "content": extract_response_text_content(response),
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cost": usage.cost,
    }
    message = Message(**params)
    db_session.add(message)
    await db_session.flush()
    return message


async def all_messages(db_session, **params) -> list[Message]:
    stmt = select(Message)
    if (conversation := params.get("conversation")) is not None:
        stmt = stmt.where(Message.conversation_id == conversation.id)
    if (order_by := params.get("order_by")) is not None:
        stmt = stmt.order_by(order_by)
    result = await db_session.execute(stmt)
    await db_session.flush()
    return list(result.scalars().all())
