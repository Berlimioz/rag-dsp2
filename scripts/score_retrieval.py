import asyncio
import json
from itertools import takewhile
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.crud.chunks import query_chunks
from rag_dsp2.db.session import LocalSession
from rag_dsp2.ingestion.embedding import embed_documents
from rag_dsp2.services.answering import retrieve_valid_chunks

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = PROJECT_ROOT / "eval"


def eval_path(filename) -> Path:
    return EVAL_DIR / filename


def load_questions(filename: str, listname: str | None = None) -> list[dict]:
    questions = []
    with open(eval_path(filename), "r", encoding="utf-8") as file:
        if listname is None:
            questions = json.load(file)
        else:
            questions = json.load(file)[listname]
    return questions


def save_questions(filename: str, questions: list[dict]):
    with open(eval_path(filename), "w", encoding="utf-8") as file:
        json.dump(questions, file, indent=2, ensure_ascii=False)


# From a questions list, returns the list enhanced
# with retrieval results
async def enhance_questions_with_query_result(
    questions: list[dict],
    settings: Settings,
    session: AsyncSession,
    query_opt: dict | None = None,
) -> list[dict]:
    query_embeddings = embed_documents(
        texts=[q["question"] for q in questions], settings=settings, input_type="query"
    )
    for query_embedding, question in zip(query_embeddings, questions, strict=True):
        raw_result = await query_chunks(
            db_session=session,
            query_vector=query_embedding,
            options={"exclude_recital": True},
        )

        chunks_res = retrieve_valid_chunks(
            references_result=raw_result, options=query_opt
        )
        question["result"] = {}
        question["result"]["chunks"] = [
            {"reference": c_res[0].reference, "distance": c_res[1]}
            for c_res in chunks_res
        ]

    return questions


def enhance_questions_with_score_retrieval(
    questions: list[dict], k_recalls: list[int]
) -> list[dict]:
    return [
        enhance_question_with_score(question, k_recalls=k_recalls)
        for question in questions
    ]


def enhance_question_with_score(question: dict, k_recalls: list[int]) -> dict:
    if not (expected_refs := question["expected"]) is None:
        result_refs = [c["reference"] for c in question["result"]["chunks"]]
        question["result"]["rank"] = "-"
        # Get the question's result's rank
        question["result"]["rank"] = rank = get_hit_rank(question)

        # Get the question's result's margin
        distance_1 = question["result"]["chunks"][0]["distance"]
        distance_2 = question["result"]["chunks"][1]["distance"]
        question["result"]["margin"] = distance_2 - distance_1
        # Get the question's result's recalls
        for k in k_recalls:
            if rank is None:
                question["result"][f"hit@{k}"] = False
            else:
                question["result"][f"hit@{k}"] = k >= rank

        # Get the question's result's decoys alert
        if not (decoys := question.get("decoys")) is None:
            set_decoys = set(decoys)
            set_expected = set(expected_refs)
            if (
                len(
                    alert_decoys := [
                        item
                        for item in takewhile(
                            lambda x: x not in set_expected, result_refs
                        )
                        if item in set_decoys
                    ]
                )
            ) > 0:
                question["result"]["alert_decoys"] = alert_decoys

    return question


def get_hit_rank(question: dict) -> int | None:
    result_refs = [c["reference"] for c in question["result"]["chunks"]]
    expected_refs = question.get("expected")
    rank = None
    k = 1
    while k <= len(result_refs) and rank is None:
        if (
            expected_mode := question.get("expected_mode")
        ) is not None and expected_mode == "all":
            if set(expected_refs) <= set(result_refs[0:k]):
                rank = k
                break
        else:
            if not set(expected_refs).isdisjoint(result_refs[0:k]):
                rank = k
                break
        k = k + 1
    return rank


def included_hit(question: list[dict], r_hit: int) -> bool:
    res = question["result"]
    expected = res.get("expected") or []
    result = True
    if (
        expected_mode := question.get("expected_mode")
    ) is not None and expected_mode == "all":
        result = len(expected) <= r_hit
    return result


def display_result(questions: list[dict]):
    recalls = {"1": [0, 0], "5": [0, 0]}
    for question in questions:
        res = question["result"]
        q_hits = {}
        for k in recalls:  # noqa: PLC0206
            if included_hit(question, int(k)):
                recalls[k][1] = recalls[k][1] + 1
                q_hits[k] = res.get(f"hit@{k}")
                if q_hits[k]:
                    recalls[k][0] = recalls[k][0] + 1

        rank = "NaN" if (q_rank := res.get("rank")) is None else q_rank
        print(
            f"{question['id']:<50} - hit@1: {'YES' if q_hits.get('1') else 'NO '} - hit@5: {'YES' if q_hits.get('5') else 'NO '} - rank: {rank:<5} - margin: {res.get('margin'):<25}"
            f" - hit@1RESULT: {get_hit1_result(res):<30}"
            f" - decoys: {get_decoys_result(res)}"
        )
    print(
        f"*** recall@1 = {recalls['1'][0]} / {recalls['1'][1]} - recall@5 = {recalls['5'][0]} / {recalls['5'][1]} ***"
    )


def get_decoys_result(question_result: dict) -> str:
    decoys_result = "No decoy"
    if alert_decoys := question_result.get("alert_decoys"):
        decoys_result = f"DECOY ALERT: {' - '.join(alert_decoys)}"
    return decoys_result


def get_hit1_result(question_result: dict) -> str:
    hit1 = question_result.get("hit@1")
    margin = question_result.get("margin")
    res = "UNDEFINED"
    if not (hit1 is None or margin is None):
        if hit1 and margin >= 0.1:
            res = "strong"
        elif hit1:
            res = "true but weak"
        elif margin < 0.1:
            res = "wrong but not far"
        else:
            res = "BAD - wrong AND confident"
    return res


if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            questions = load_questions("questions.json", "questions")
            questions_with_result = await enhance_questions_with_query_result(
                questions=questions, settings=get_settings(), session=session
            )
            save_questions(
                filename="questions_with_result.json", questions=questions_with_result
            )
            questions_with_result = load_questions("questions_with_result.json")
            full_result = enhance_questions_with_score_retrieval(
                questions=questions_with_result, k_recalls=[1, 5]
            )
            display_result(full_result)

    asyncio.run(main())
