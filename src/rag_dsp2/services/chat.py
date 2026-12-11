from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings
from rag_dsp2.crud.conversations import (
    all_messages,
    create_conversation,
    create_message,
    create_message_from_anthropic_response,
    get_conversation,
)
from rag_dsp2.db.models import Conversation, Message
from rag_dsp2.llm.calls import claude_response
from rag_dsp2.llm.client import LLMClient
from rag_dsp2.schemas.chat import ChatIn, ChatOut
from rag_dsp2.schemas.llm import ClaudeModeEnum
from rag_dsp2.services.errors import ConversationNotFound


async def run_chat(
    input: ChatIn, db_session: AsyncSession, client: LLMClient, settings: Settings
) -> ChatOut:
    conversation = await get_or_create_conversation(db_session=db_session, input=input)
    if conversation is None:
        raise ConversationNotFound()
    messages = await initialize_messages(
        db_session=db_session, conversation=conversation, input=input
    )
    response = await ask_claude(
        [m.claude_message_params() for m in messages], client=client, settings=settings
    )
    reply_message = await create_message_from_anthropic_response(
        db_session=db_session, response=response, conversation=conversation
    )
    await db_session.commit()
    return ChatOut(
        conversation_id=conversation.id,
        reply=reply_message.content,
        usage=[reply_message.extract_usage()],
    )


async def get_or_create_conversation(
    db_session: AsyncSession, input: ChatIn
) -> Conversation:
    if input.conversation_id == None:
        conversation = await create_conversation(db_session)
        input.conversation_id = conversation.id
    return await get_conversation(
        db_session=db_session, conversation_id=input.conversation_id
    )


async def initialize_messages(
    db_session: AsyncSession, conversation: Conversation, input: ChatIn
) -> list[Message]:
    messages = await all_messages(
        db_session=db_session, conversation=conversation, order_by=Message.id
    )
    messages.append(
        await create_message(db_session, conversation, input.message, "user")
    )
    return messages


async def ask_claude(messages: list[dict], client: LLMClient, settings: Settings):
    return await claude_response(
        ClaudeModeEnum.CREATE,
        messages=messages,
        client=client,
        settings=settings,
        options={},
    )
