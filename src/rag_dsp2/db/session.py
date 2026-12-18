from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from rag_dsp2.core.config import get_settings
from rag_dsp2.db.models import Base

engine = create_async_engine(get_settings().database_url, echo=False)
LocalSession = async_sessionmaker(engine, expire_on_commit=False)


async def create_tables():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector "))
        await conn.run_sync(Base.metadata.create_all)
