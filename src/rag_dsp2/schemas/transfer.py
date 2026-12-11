from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, Field

from rag_dsp2.schemas.usage import RequestUsage


class ExtractIn(BaseModel):
    raw_text: Annotated[str, Field(min_length=50)]


class InvalidReason(StrEnum):
    INSUFFICIENT_BALANCE = "Insufficient balance"


class ExtractOut(BaseModel):
    beneficiary: str
    iban: Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]
    amount: Decimal
    due_date: date | None = None


class TransferOrder(BaseModel):
    beneficiary: str
    iban: Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]
    amount: Decimal
    due_date: date | None = None
    valid: bool
    invalid_reason: InvalidReason | None = None


class ExtractResult(BaseModel):
    transfer_order: TransferOrder | None = None
    usage: list[RequestUsage]
    fail_reason: str | None = None
