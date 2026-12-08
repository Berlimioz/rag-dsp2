from fastapi import APIRouter

from rag_dsp2.api.routes import documents

api_router = APIRouter(prefix="/v1")
api_router.include_router(documents.router)
