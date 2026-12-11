from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field

ShortText = Annotated[str, Field(min_length=1, max_length=200)]
TextMin50 = Annotated[str, Field(min_length=50)]
Reference = Annotated[str, Field(pattern=r"^DSP2-art-\d{1,3}$")]


class DocumentIn(BaseModel):
    title: ShortText
    text: TextMin50
    reference: Reference
    publication_date: date | None = None


class DocumentOut(BaseModel):
    id: int
    title: ShortText
    reference: Reference
