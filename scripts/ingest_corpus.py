import asyncio

from rag_dsp2.core.config import get_settings
from rag_dsp2.crud.chunks import chunk_stats, clear_chunks
from rag_dsp2.db.session import LocalSession
from rag_dsp2.services.corpus_ingestion import ingest_corpus

if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            await clear_chunks(db_session=session)
            await ingest_corpus(settings=get_settings(), db_session=session)
            print(await chunk_stats(db_session=session))

    asyncio.run(main())
