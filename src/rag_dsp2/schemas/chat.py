from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from rag_dsp2.schemas.usage import RequestUsage


class ChatIn(BaseModel):
    conversation_id: UUID | None = None
    message: Annotated[str, Field(min_length=1)]


class ChatOut(BaseModel):
    conversation_id: UUID
    reply: str
    usage: list[RequestUsage]
