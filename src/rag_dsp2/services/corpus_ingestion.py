from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings
from rag_dsp2.crud.chunks import create_chunks
from rag_dsp2.ingestion.chunking import MAX_CHARS, chunk_act
from rag_dsp2.ingestion.dsp2_corpus import CELEXES, parse_corpus
from rag_dsp2.ingestion.embedding import embed_documents


async def ingest_corpus(
    settings: Settings,
    db_session: AsyncSession,
    celexes=None,
    max_chars: int = MAX_CHARS,
):
    if celexes is None:
        celexes = CELEXES
    corpus_chunks = []
    for celex in celexes:
        parsed_act = parse_corpus(celex)
        corpus_chunks += chunk_act(act=parsed_act, max_chars=max_chars)

    embeddings = embed_documents(
        texts=[c.text for c in corpus_chunks], settings=settings
    )
    await create_chunks(
        db_session=db_session, chunks=corpus_chunks, embeddings=embeddings
    )
    await db_session.commit()
