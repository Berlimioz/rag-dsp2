from fastapi import APIRouter

from rag_dsp2.schemas.document import DocumentIn, DocumentOut
from rag_dsp2.services.documents import in_to_out_document

router = APIRouter(tags=["documents"])


@router.post("/documents", status_code=201)
async def documents(document: DocumentIn) -> DocumentOut:
    return in_to_out_document(document)
