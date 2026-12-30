from enum import Enum

from pydantic import BaseModel, Field

from rag_dsp2.schemas.usage import RequestUsage


class RagOutoutTypeEnum(str, Enum):
    successful = "Réponse reçue"
    failed = "Un problème est survenu"


class RagAnswer(BaseModel):
    answer: str
    references: list[str]
    no_reference_found: bool | None = False


class RagOutput(BaseModel):
    rag_answer: RagAnswer | None = None
    output_result_state: RagOutoutTypeEnum | None = RagOutoutTypeEnum.failed
    output_error_message: str | None = None
    usages: list[RequestUsage] = Field(default_factory=list)
    query_references: list[tuple[str, float]] | None = None
