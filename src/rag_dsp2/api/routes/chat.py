from fastapi import APIRouter, HTTPException

from rag_dsp2.api.deps import LLMClientDep, SessionDep, SettingsDep
from rag_dsp2.schemas.chat import ChatIn, ChatOut
from rag_dsp2.services.chat import run_chat
from rag_dsp2.services.errors import ServiceError

router = APIRouter(tags=["chat"])


@router.post("/chat", status_code=200)
async def chat(
    input: ChatIn, db_session: SessionDep, client: LLMClientDep, settings: SettingsDep
) -> ChatOut:
    try:
        result = await run_chat(
            input=input, db_session=db_session, client=client, settings=settings
        )
    except ServiceError as err:
        raise HTTPException(**err.http_exception_params())

    return result
