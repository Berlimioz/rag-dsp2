import asyncio

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from rag_dsp2.core.config import Settings
from rag_dsp2.core.utils import whitelisted_dict
from rag_dsp2.crud.chunks import get_distinct_chunks_by_references, query_chunks
from rag_dsp2.db.models import Chunk as DbChunk
from rag_dsp2.ingestion.embedding import query_embedding
from rag_dsp2.llm.calls import claude_response
from rag_dsp2.llm.client import LLMClient
from rag_dsp2.llm.utils import claude_text_message_content
from rag_dsp2.schemas.llm import ClaudeModeEnum
from rag_dsp2.schemas.rag import RagAnswer, RagOutoutTypeEnum, RagOutput
from rag_dsp2.schemas.usage import RequestUsage
from rag_dsp2.services.extraction import (
    append_response_content_to,
    append_response_usage_to,
)


def set_default_options(options: dict | None = None):
    if options is None:
        options = {}
    # By default we exclude recital from chunks to retrieve
    if "exclude_recital" not in options:
        options["exclude_recital"] = True
    return options


async def answer_query(
    query: str,
    settings: Settings,
    session: AsyncSession,
    llm_client: LLMClient,
    messages: list | None = None,
    options: dict | None = None,
) -> RagOutput:
    options = set_default_options(options)
    # We retrieve the 5 best results for the query
    raw_result = await get_raw_query_result(
        query=query, settings=settings, session=session, options=options
    )
    references_result = retrieve_valid_chunks(raw_result, options)
    if messages is None:
        messages = []
    messages.append(
        {
            "role": "user",
            "content": build_rag_query_message_content(
                query=query, references_result=references_result
            ),
        }
    )
    usages = []
    rag_output = RagOutput(
        query_references=[
            (chunk.reference, distance) for chunk, distance in references_result
        ]
    )
    rag_answer = None
    try:
        rag_answer = await rag_answer_from(
            messages=messages,
            usages=usages,
            client=llm_client,
            settings=settings,
            db_session=session,
        )
        rag_output.output_result_state = RagOutoutTypeEnum.successful
        rag_output.rag_answer = rag_answer
    except AnsweringError as err:
        rag_output.output_result_state = RagOutoutTypeEnum.failed
        rag_output.output_error_message = "\n******\n".join(
            [err, "--- Historique des messages ---"] + messages
        )
    rag_output.usages = usages
    return rag_output


async def rag_answer_from(
    messages: list,
    usages: list,
    client: LLMClient,
    settings: Settings,
    db_session: AsyncSession,
    retry=0,
    max_retry=3,
) -> RagAnswer:
    rag_answer = None
    try:
        response = await ask_claude(
            messages, usages=usages, client=client, settings=settings
        )
        rag_answer = response.parsed_output
        await validate_rag_answer_references(
            rag_answer=rag_answer, db_session=db_session
        )
    except (ValidationError, InvalidReferenceError) as err:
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
            rag_answer = await rag_answer_from(
                messages,
                usages,
                client,
                settings,
                db_session=db_session,
                retry=retry + 1,
                max_retry=max_retry,
            )
        else:
            raise AnsweringError(
                "Too many tries ({max_retry}) : The agent could not find a satisfying answer for the given query"
            )
    return rag_answer


async def validate_rag_answer_references(
    db_session: AsyncSession, rag_answer: RagAnswer
):
    distinct_references = rag_answer.references
    real_chunks = [
        res[0]
        for res in await get_distinct_chunks_by_references(
            db_session=db_session, references=distinct_references
        )
    ]
    fake_references = list(
        set(distinct_references) - {c.reference for c in real_chunks}
    )
    if len(fake_references) > 0:
        raise InvalidReferenceError(
            f"Those references have not been found in our DSP2 corpus data: {' - '.join(fake_references)}. Never invente a reference, use only those I gave you."
        )


def retrieve_valid_chunks(
    references_result: list[tuple[DbChunk, float]], options: dict | None = None
) -> list[tuple[DbChunk, float]]:
    chunk_distance_list = []
    options = whitelisted_dict(["distance_limit"], options)
    distance_limit = options.get("distance_limit")
    for chunk, distance in references_result:
        if distance_limit is None or distance <= distance_limit:
            chunk_distance_list.append((chunk, distance))
    return chunk_distance_list


def build_rag_query_message_content(
    query: str, references_result: list[tuple[DbChunk, float]]
) -> str:

    message_content = [claude_text_message_content(query)]
    if len(references_result) == 0:
        message_content.append(
            claude_text_message_content(
                "Aucune référence n'existe dans le corpus officiel pour répondre à la question"
            )
        )

    else:
        message_content.append(
            claude_text_message_content(
                "Utilise ces textes de référence pour répondre :"
            )
        )
        for chunk, _distance in sorted(
            references_result, key=lambda item: item[1], reverse=True
        ):
            message_content.append(claude_text_message_content(chunk.to_s()))
    return message_content


async def get_raw_query_result(
    query: str, settings: Settings, session: AsyncSession, options: dict | None = None
):
    query_vector = await async_query_embedding(query=query, settings=settings)
    raw_result = await query_chunks(
        db_session=session,
        query_vector=query_vector,
        limit=5,
        options=options,
    )
    return raw_result


async def async_query_embedding(query: str, settings: Settings):
    return await asyncio.to_thread(query_embedding, query=query, settings=settings)


async def ask_claude(
    messages, usages: list[RequestUsage], client: LLMClient, settings: Settings
):
    response = await claude_response(
        mode=ClaudeModeEnum.PARSE,
        messages=messages,
        client=client,
        settings=settings,
        options={
            "system": "Tu es un expert en conformité DSP2",
            "output_format": RagAnswer,
            "max_tokens": settings.rag_answer_max_token,
        },
    )
    append_response_content_to(response, messages)
    append_response_usage_to(response, usages)
    return response


class AnsweringError(Exception):
    pass


class InvalidReferenceError(Exception):
    pass
