import asyncio

from rag_dsp2.core.config import get_settings
from rag_dsp2.db.session import LocalSession
from rag_dsp2.llm.client import create_llm_client
from rag_dsp2.schemas.rag import RagAnswer, RagOutput
from rag_dsp2.services.answering import answer_query


def display_rag_answer(rag_answer: RagAnswer):
    print("--------------------------------------")
    print("------------- ANSWER -----------------")
    print("--------------------------------------")
    print(rag_answer.answer)
    print("--------------------------------------")
    print("----------- REFERENCES ---------------")
    print("--------------------------------------")
    if rag_answer.no_reference_found:
        print("NO REFERENCE FOUND.")
    else:
        print(", ".join([ref[0] for ref in rag_answer.references]))
    print("--------------------------------------")


def display_rag_output(rag_output: RagOutput):
    print(f"--- Rag Output : {rag_output.output_result_state} ---")
    if not rag_output.output_error_message is None:
        print(f"*** RAG ERROR: {rag_output.output_error_message}")
    if not (rag_answer := rag_output.rag_answer) is None:
        display_rag_answer(rag_answer)
    print("--- Rag End ---")


if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            settings = get_settings()
            client = create_llm_client(settings)

            test_queries = [
                # {
                #    "query": "Un paiement sans contact de 40 euros en magasin, faut-il une authentification forte ?",
                #    "expected": "RTS-SCA-art-11#0",
                #    "plausible": ["RTS-SCA-art-16#0"],
                # },
                # {
                #    "query": "Mon agrégateur de comptes peut-il rafraîchir mes soldes toutes les heures sans me redemander de m'authentifier ?",
                #    "expected": "RTS-SCA-art-36#1",
                #    "plausible": ["RTS-SCA-art-10#0", "DSP2-art-67#0", "DSP2-art-33#0"],
                # },
                # {
                #    "query": "Combien reste à la charge du client si sa carte est volée et utilisée avant qu'il fasse opposition ?",
                #    "expected": "DSP2-art-74#0",
                #    "leurre": ["RTS-SCA-art-11#0"],
                # },
                {"query": "Quel est le taux du livret A ?"},
            ]

            for test in test_queries:
                query = test.get("query")
                print(
                    f"\n================================\n\n--- Question : {query} ---"
                )
                rag_output = await answer_query(
                    query=query,
                    settings=settings,
                    session=session,
                    llm_client=client,
                    options={},
                )
                display_rag_output(rag_output)
                print("\n\n")

    asyncio.run(main())
