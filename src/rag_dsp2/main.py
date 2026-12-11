from contextlib import asynccontextmanager

from fastapi import FastAPI

from rag_dsp2.api.router import api_router
from rag_dsp2.api.routes import health
from rag_dsp2.core.config import get_settings
from rag_dsp2.llm.client import create_llm_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with create_llm_client(get_settings()) as client:
        app.state.llm_client = client
        yield


app = FastAPI(title="API DSP2", version="0.0.1", lifespan=lifespan)
app.include_router(health.router)
app.include_router(api_router)
