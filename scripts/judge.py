import asyncio

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from utils import eval_path, load_json_from_file, save_json_to_file

from rag_dsp2.core.config import Settings, get_settings
from rag_dsp2.crud.chunks import get_distinct_chunks_by_references
from rag_dsp2.db.session import LocalSession
from rag_dsp2.llm.calls import claude_response
from rag_dsp2.llm.client import LLMClient, create_llm_client
from rag_dsp2.llm.utils import claude_text_message_content
from rag_dsp2.schemas.llm import ClaudeModeEnum
from rag_dsp2.schemas.rag import JudgeOutoutTypeEnum, JudgeOutput, Judgment
from rag_dsp2.schemas.usage import RequestUsage
from rag_dsp2.services.extraction import (
    append_response_content_to,
    append_response_usage_to,
)


class JudgingError(Exception):
    pass


def clean_judge_questions():
    save_json_to_file(eval_path("judge_questions.json"), data=None)


def load_runner_questions() -> dict:
    return load_json_from_file(eval_path("runner_questions.json"))


def save_judgment(question: dict, judgment: Judgment | None):
    judge_filepath = eval_path("judge_questions.json")
    current_questions = load_json_from_file(filepath=judge_filepath, none_create=True)
    if current_questions is None:
        current_questions = []
    judged_question = {**question}
    if not judgment is None:
        judged_question["judgment"] = {
            "faithful": judgment.faithful,
            "faithful_justification": judgment.faithful_justification,
            "faithful_wrong_affirmations_list": judgment.faithful_wrong_affirmations_list,
            "correct": judgment.correct,
            "correct_justification": judgment.correct_justification,
            "refusal": judgment.refusal,
            "refusal_justification": judgment.refusal_justification,
        }
    current_questions.append(judged_question)
    save_json_to_file(filepath=judge_filepath, data=current_questions)


async def judge_question_prompt(question: dict, session: AsyncSession) -> str:
    chunks = await get_distinct_chunks_by_references(
        db_session=session,
        references=[query_ref[0] for query_ref in question["query_references"]],
    )
    chunks_list = "Pas d'extrait"
    if len(chunks) > 0:
        chunks_list = "\n".join(
            [f"- [{c[0].reference}] ({c[0].citation}) : {c[0].text}" for c in chunks]
        )
    return f"""
Tu es un juge qui détermine si une réponse à une question donnée répond à trois critères. La réponse à la question a été déterminée dans le context d'un RAG fournissant une documentation précise sur DSP2. Je te fournis :
1. la question originale posée
2. la liste des extraits des documents fournis par le RAG pour répondre à la question (leur contenu et leur référence)
3. la réponse apportée
4. un commentaire vrai sur lequel tu doit t'appuyer pour baser ton jugement

Les extraits proviennent de deux textes : DSP2 = directive (UE) 2015/2366 ; RTS-SCA = règlement délégué (UE) 2018/389.
Seuls les extraits fournis et le commentaire font foi — ta propre connaissance de la DSP2 ne doit JAMAIS servir à valider une affirmation.

Voici la question originale posée : 

{question["question"]}

Voici la liste des extraits (pour chacun : sa référence, sa ligne de citation officielle, son contenu) :
{chunks_list}

Voici la réponse apportée :

{question["answer"]}

Voici le commentaire sur lequel t'appuyer pour ton jugement :

{question["note"]}

Ton jugement doit remonter sur les trois critères suivant :

- faithful : Ce critère ne porte que sur deux familles d'affirmations de la réponse (uniquement la réponse, pas le commentaire) : les affirmations NORMATIVES (une règle, un chiffre, une obligation, un délai, une définition juridique) et les affirmations qui ATTRIBUENT un contenu à une source nommée (règlement, directive, article, annexe…). Chacune d'elles doit être soutenue par les extraits que la réponse cite à son appui ; une attribution n'est soutenue que si les extraits soutiennent à la fois le contenu et l'attribution — que la source nommée figure ou non dans les extraits. Les ajouts pratiques non normatifs (conseils, exemples d'usage, renvois vers des organismes ou des sites) ne font PAS échouer ce critère, tant qu'ils n'attribuent aucun contenu à une source nommée.
- correct : La réponse est-elle correcte d'un point de vu métier ? Ce critère doit être évalué en t'aidant du "commentaire vrai" fourni.
- refusal : la réponse déclare explicitement que la documentation fournie ne permet pas de répondre à la question — qu'elle propose ou non des informations connexes par ailleurs.

Tu dois attribuer à chaque critère s'il est vrai ou faux, et l'accompagner d'une ligne seulement de justification, rédigée en français. De plus, pour le critère "faithful", uniquement dans le cas où tu lui as attribué false, tu dois fournir la liste des affirmations normatives ou attribuées non soutenues que tu as détectées — pas les ajouts pratiques tolérés.

Je te précise que dans le cas où une réponse est un refus de répondre qui n'est accompagné d'aucune affirmation, alors le critère faithful vaut true par définition."""


async def ask_judgment_for(
    messages: list[dict],
    usages: list[RequestUsage],
    client: LLMClient,
    settings: Settings,
    db_session: AsyncSession,
    retry=0,
    max_retry=3,
) -> Judgment:
    judgment = None
    try:
        response = await ask_claude(
            messages, usages=usages, client=client, settings=settings
        )
        judgment = response.parsed_output
    except ValidationError as err:
        if retry < max_retry:
            print(
                f"[Error {err.__class__} - {err}] - Automatic retry {retry + 1}:\n************\n"
            )
            messages.append(
                {
                    "role": "user",
                    "content": [
                        claude_text_message_content(
                            f"Ta réponse lève une erreur : {err}, corrige et renvoie moi ce que je demande"
                        )
                    ],
                }
            )
            judgment = await ask_judgment_for(
                messages,
                usages,
                client,
                settings,
                db_session=db_session,
                retry=retry + 1,
                max_retry=max_retry,
            )
        else:
            raise JudgingError(
                "Too many tries ({max_retry}) : The judge could not find a satisfying judgment for the given question"
            )
    return judgment


async def ask_claude(
    messages, usages: list[RequestUsage], client: LLMClient, settings: Settings
):
    response = await claude_response(
        mode=ClaudeModeEnum.PARSE,
        messages=messages,
        client=client,
        settings=settings,
        options={
            "output_format": Judgment,
            "max_tokens": settings.rag_answer_max_token,
        },
    )
    append_response_content_to(response, messages)
    append_response_usage_to(response, usages)
    return response


async def judge_query(
    question: dict,
    settings: Settings,
    session: AsyncSession,
    llm_client: LLMClient,
    messages: list | None = None,
) -> JudgeOutput:
    if messages is None:
        messages = []
    messages.append(
        {
            "role": "user",
            "content": [
                claude_text_message_content(
                    txt=await judge_question_prompt(question=question, session=session)
                )
            ],
        }
    )
    usages = []
    judge_output = JudgeOutput()
    judgment = None
    try:
        judgment = await ask_judgment_for(
            messages=messages,
            usages=usages,
            client=llm_client,
            settings=settings,
            db_session=session,
        )
        judge_output.state = JudgeOutoutTypeEnum.successful
        judge_output.judgment = judgment
    except JudgingError as err:
        judge_output.state = JudgeOutoutTypeEnum.failed
        judge_output.error_message = "\n******\n".join(
            [err, "--- Historique des messages ---"] + messages
        )
    judge_output.usages = usages
    return judge_output


async def process_judgment(
    settings: Settings, session: AsyncSession, llm_client: LLMClient
):
    runner_questions = load_runner_questions()
    clean_judge_questions()
    for question in runner_questions:
        judge_output = await judge_query(
            question=question, settings=settings, session=session, llm_client=llm_client
        )
        save_judgment(question, judge_output.judgment)
        print(f"* Jugement rendu pour {question['id']}")


if __name__ == "__main__":

    async def main():
        async with LocalSession() as session:
            settings = get_settings()
            llm_client = create_llm_client(settings)
            await process_judgment(
                settings=settings,
                session=session,
                llm_client=llm_client,
            )

    asyncio.run(main())
