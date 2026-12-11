from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.db.session import LocalSession
from rag_dsp2.llm.client import LLMClient


def get_llm_client(request: Request) -> LLMClient:
    return request.app.state.llm_client


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with LocalSession() as session:
        yield session


LLMClientDep = Annotated[LLMClient, Depends(get_llm_client)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
