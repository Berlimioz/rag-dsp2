from fastapi import APIRouter, HTTPException

from rag_dsp2.api.deps import LLMClientDep, SettingsDep
from rag_dsp2.schemas.transfer import ExtractIn, ExtractResult
from rag_dsp2.services.errors import ServiceError
from rag_dsp2.services.extraction import extract_transfer

router = APIRouter(tags=["extract"])


@router.post("/extract", status_code=200)
async def extract(
    input: ExtractIn, client: LLMClientDep, settings: SettingsDep
) -> ExtractResult:
    try:
        result = await extract_transfer(input=input, client=client, settings=settings)
    except ServiceError as err:
        raise HTTPException(**err.http_exception_params())

    return result
