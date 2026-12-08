from datetime import date
from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, Decimal, Field, PositiveInt

router = APIRouter(tags=["extract"])

class TransferOrder(BaseModel):
    beneficiary: str
    iban: Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]
    amount: Decimal
    due_date: date | None = None
    valid: bool
    invalid_reason: str | None = None

class ExtractError(BaseModel):
    code: Annotated[str, Field(pattern=r"^[A-Z0-9]{3}$")]
    messages: str

class RequestUsage(BaseModel):
    input_tokens: PositiveInt
    output_tokens: PositiveInt
    cache_creation_input_tokens: PositiveInt
    cache_read_input_tokens: PositiveInt
    model: str
    ttl: str

class ExtractUsage(BaseModel):
    calls: list

class ExtractResult(BaseModel):
    transfer_order: TransferOrder | None
    error: ExtractError | None
    usage: ExtractUsage | None
