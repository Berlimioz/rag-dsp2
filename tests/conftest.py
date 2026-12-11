import asyncio

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from rag_dsp2.api.deps import get_db_session
from rag_dsp2.core.config import get_settings
from rag_dsp2.main import app


@pytest.fixture
def db_sessionmaker():
    """A test engine that pools nothing, plugged into the app.

    `NullPool`: every connection is really closed when returned, so none
    survives the event loop of the test that opened it.
    """
    engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_db_session():
        async with maker() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db_session
    yield maker


def run_async_statement(maker, statement):
    return asyncio.run(async_statement(maker, statement))


async def async_statement(maker, statement):
    async with maker() as session:
        result = await session.execute(statement)
        return list(result.scalars().all())
