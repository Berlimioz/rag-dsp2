from typing import Annotated

from fastapi import Depends, Request

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.llm.client import LLMClient


def get_llm_client(request: Request) -> LLMClient:
    return request.app.state.llm_client

LLMClientDep = Annotated[LLMClient, Depends(get_llm_client)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
