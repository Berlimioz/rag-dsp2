from datetime import date
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="API DSP2", version="0.0.1")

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


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/documents", status_code=201)
async def documents(document: DocumentIn) -> DocumentOut:
    docout = DocumentOut(
        id=123,  # temporaire
        title=document.title,
        reference=document.reference,
    )

    return docout
