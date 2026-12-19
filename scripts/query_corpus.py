import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.crud.chunks import query_chunks, query_chunks_statement
from rag_dsp2.db.session import LocalSession
from rag_dsp2.ingestion.embedding import query_embedding


async def print_query_plan(
    db_session: AsyncSession, query_vector: list[float], options: dict | None = None
):
    stmt = query_chunks_statement(query_vector, options=options)
    print("- print_query_plan START -")
    sql = str(stmt.compile(compile_kwargs={"literal_binds": True}))
    db_plan_result = (await db_session.execute(text("EXPLAIN " + sql))).scalars().all()
    for line in db_plan_result:
        print(line[:200])

    print("- print_query_plan END -")


async def print_query_result(
    query: str,
    settings: Settings,
    session: AsyncSession,
    disable_seqscan: bool = False,
    options: dict | None = None,
):
    query_vector = query_embedding(query=query, settings=settings)
    if disable_seqscan:
        await session.execute(text("SET enable_seqscan = off"))
    await print_query_plan(
        db_session=session, query_vector=query_vector, options=options
    )

    result = await query_chunks(
        db_session=session,
        query_vector=query_vector,
        limit=5,
        options=options,
    )
    if disable_seqscan:
        await session.execute(
            text("SET enable_seqscan = on")
        )  # We put back enable_seqscan !
    print(f"Marge : {result[1][1] - result[0][1]}")
    max_ref_len = max(len(sub_arr[0].reference) for sub_arr in result)
    for index, res in enumerate(result):
        c = res[0]
        print(f"#{index + 1} {c.reference:{max_ref_len}} - Distance {res[1]:.4f}")


if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            test_queries = [
                {
                    "query": "Un paiement sans contact de 40 euros en magasin, faut-il une authentification forte ?",
                    "expected": "RTS-SCA-art-11#0",
                    "plausible": ["RTS-SCA-art-16#0"],
                },
                {
                    "query": "Mon agrégateur de comptes peut-il rafraîchir mes soldes toutes les heures sans me redemander de m'authentifier ?",
                    "expected": "RTS-SCA-art-36#1",
                    "plausible": ["RTS-SCA-art-10#0", "DSP2-art-67#0", "DSP2-art-33#0"],
                },
                {
                    "query": "Combien reste à la charge du client si sa carte est volée et utilisée avant qu'il fasse opposition ?",
                    "expected": "DSP2-art-74#0",
                    "leurre": ["RTS-SCA-art-11#0"],
                },
            ]

            for test in test_queries:
                query_info = [f"{k}: {v}" for k, v in test.items()]
                print(f"--- {' - '.join(query_info)} ---")
                await print_query_result(
                    query=test.get("query"),
                    settings=get_settings(),
                    session=session,
                    disable_seqscan=True,
                    options={"exclude_recital": True},
                )

    asyncio.run(main())


# *** Résultats obtenus : ***
#
# --- query: Un paiement sans contact de 40 euros en magasin, faut-il une authentification forte ? - expected: RTS-SCA-art-11#0 - plausible: ['RTS-SCA-art-16#0'] ---
# Marge : 0.017813052890925052
# #1 RTS-SCA-rct-12#0 - Distance 0.3479
# #2 RTS-SCA-art-11#0 - Distance 0.3657
# #3 RTS-SCA-rct-11#0 - Distance 0.3675
# #4 RTS-SCA-art-16#0 - Distance 0.3925
# #5 RTS-SCA-rct-14#0 - Distance 0.4144
#
# --- query: Mon agrégateur de comptes peut-il rafraîchir mes soldes toutes les heures sans me redemander de m'authentifier ? - expected: RTS-SCA-art-36#1 - plausible: ['RTS-SCA-art-10#0', 'DSP2-art-67#0', 'DSP2-art-33#0'] ---
# Marge : 0.01648439346981967
# #1 RTS-SCA-art-36#1 - Distance 0.4701
# #2 RTS-SCA-art-10#0 - Distance 0.4866
# #3 RTS-SCA-rct-10#0 - Distance 0.4886
# #4 RTS-SCA-art-14#0 - Distance 0.5353
# #5 RTS-SCA-rct-17#0 - Distance 0.5528
#
# --- query: Combien reste à la charge du client si sa carte est volée et utilisée avant qu'il fasse opposition ? - expected: DSP2-art-74#0 - leurre: ['RTS-SCA-art-11#0'] ---
# Marge : 0.007299626738601517
# #1 DSP2-rct-71#0   - Distance 0.4218
# #2 DSP2-art-74#0   - Distance 0.4291
# #3 DSP2-art-69#0   - Distance 0.4996
# #4 RTS-SCA-anx-1#0 - Distance 0.5018
# #5 DSP2-art-73#0   - Distance 0.5107
