from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.utils import whitelisted_dict
from rag_dsp2.db.models import Chunk as DbChunk
from rag_dsp2.schemas.chunk import Chunk as SchemaChunk


async def clear_chunks(db_session: AsyncSession):
    stmt = delete(DbChunk)
    result = await db_session.execute(stmt)
    return result.rowcount


async def all_chunks(db_session: AsyncSession) -> list[DbChunk]:
    stmt = select(DbChunk)
    result = await db_session.execute(stmt)
    return list(result.scalars().all())


async def create_chunks(
    db_session: AsyncSession, chunks: list[SchemaChunk], embeddings: list[list[float]]
) -> list[DbChunk]:
    db_chunks = [
        DbChunk(
            reference=c.reference,
            index=c.index,
            citation=c.citation,
            text=c.text,
            embedding=e,
        )
        for c, e in zip(chunks, embeddings, strict=True)
    ]
    db_session.add_all(db_chunks)
    await db_session.flush()
    return db_chunks


async def chunk_stats(db_session: AsyncSession) -> list[tuple[int, int]]:
    """Row count per embedding dimension. One row means one dimension in base."""
    dims = func.vector_dims(DbChunk.embedding)
    result = await db_session.execute(select(func.count(), dims).group_by(dims))
    return list(result.all())


class InvalidOptionError(Exception):
    pass


def query_chunks_statement(
    query_vector: list[float], limit: int = 5, options: dict | None = None
):
    distance = DbChunk.embedding.cosine_distance(query_vector)
    stmt = select(DbChunk, distance.label("distance"))
    options = whitelisted_dict(["exclude_recital"], options)

    if options.get("exclude_recital"):
        stmt = stmt.where(DbChunk.reference.not_like("%-rct-%"))
    return stmt.order_by("distance").limit(limit)


async def get_distinct_chunks_by_references(
    db_session: AsyncSession, references: list[str]
) -> list[DbChunk]:
    stmt = select(DbChunk).where(DbChunk.reference.in_(references)).distinct()
    result = await db_session.execute(stmt)
    return list(result.all())


async def query_chunks(
    db_session: AsyncSession,
    query_vector: list[float],
    limit: int = 5,
    options: dict | None = None,
) -> list[DbChunk]:
    result = await db_session.execute(
        query_chunks_statement(query_vector=query_vector, limit=limit, options=options)
    )
    return list(result.all())
