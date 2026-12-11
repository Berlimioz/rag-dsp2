from decimal import Decimal

from pydantic import BaseModel, NonNegativeInt


class RequestUsage(BaseModel):
    input_tokens: NonNegativeInt | None = 0
    output_tokens: NonNegativeInt | None = 0
    cache_creation_input_tokens: NonNegativeInt | None = 0
    cache_read_input_tokens: NonNegativeInt | None = 0
    model: str | None = None
    cost: Decimal | None = None
