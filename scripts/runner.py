# The goal of runner is to take an input file containing questions, to feed it to the RAG and save the response in an output file.
# This output file must keep the information of the input file, and add extra information.


import asyncio

from sqlalchemy.ext.asyncio import AsyncSession
from utils import eval_path, load_json_from_file, save_json_to_file

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.db.session import LocalSession
from rag_dsp2.llm.client import LLMClient, create_llm_client
from rag_dsp2.schemas.rag import RagOutput
from rag_dsp2.services.answering import answer_query


def load_eval_questions(filename):
    eval_data = load_json_from_file(eval_path("questions.json"))
    if eval_data is None:
        eval_data = {}
    return eval_data["out_of_corpus"] + eval_data["questions"]


def clean_runner_questions():
    save_json_to_file(eval_path("runner_questions.json"), data=None)


def save_question_with_output(question: dict, rag_output: RagOutput):
    runner_filepath = eval_path("runner_questions.json")
    current_questions = load_json_from_file(filepath=runner_filepath, none_create=True)
    if current_questions is None:
        current_questions = []
    current_questions.append(
        {
            "id": question["id"],
            "question": question["question"],
            "note": question["note"],
            "query_references": rag_output.query_references,
            "answer": rag_output.rag_answer.answer,
            "answer_references": rag_output.rag_answer.references,
        }
    )
    save_json_to_file(filepath=runner_filepath, data=current_questions)


# This feeds the question to the RAG and retrieves the responding model's answer.
async def run(
    question: dict, settings: Settings, session: AsyncSession, llm_client: LLMClient
) -> RagOutput:
    return await answer_query(
        query=question["question"],
        settings=settings,
        session=session,
        llm_client=llm_client,
    )


async def process_runner(
    settings: Settings, session: AsyncSession, llm_client: LLMClient
):
    clean_runner_questions()
    for question in load_eval_questions("questions.json"):
        rag_output = await run(
            question=question, settings=settings, session=session, llm_client=llm_client
        )
        save_question_with_output(question=question, rag_output=rag_output)
        print(f"* Question {question['id']} done")


if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            settings = get_settings()
            llm_client = create_llm_client(settings)
            await process_runner(
                settings=settings,
                session=session,
                llm_client=llm_client,
            )

    asyncio.run(main())
