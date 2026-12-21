from contextlib import asynccontextmanager

from anthropic import (
    APIConnectionError,
    APITimeoutError,
    InternalServerError,
    RateLimitError,
)

from rag_dsp2.core.config import Settings
from rag_dsp2.llm.client import LLMClient
from rag_dsp2.schemas.llm import ClaudeModeEnum
from rag_dsp2.services.errors import LLMRateLimited, LLMTimeout, LLMUnavailable


def response_text(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")


@asynccontextmanager
async def translated_sdk_errors():
    try:
        yield
    except RateLimitError as err:
        raise LLMRateLimited(
            err.message, err.response.headers.get("retry-after")
        ) from err
    except APITimeoutError as err:
        raise LLMTimeout(err.message) from err
    except (APIConnectionError, InternalServerError) as err:
        raise LLMUnavailable(err.message) from err


async def claude_response(
    mode: ClaudeModeEnum,
    messages,
    client: LLMClient,
    settings: Settings,
    options: list | None = None,
):
    if options is None:
        options = {}
    params = {"messages": messages}

    for opt_key in ["system", "output_format", "max_tokens", "model"]:
        if (val := options.get(opt_key)) is not None:
            params[opt_key] = val

    async with translated_sdk_errors():
        response = None
        match mode:
            case ClaudeModeEnum.PARSE:
                params["model"] = params.get("model") or settings.extraction_model
                params["max_tokens"] = (
                    params.get("max_tokens") or settings.extraction_max_tokens
                )
                response = await client.messages.parse(**params)  # extraction
            case ClaudeModeEnum.CREATE:
                params["model"] = params.get("model") or settings.chat_model
                params["max_tokens"] = (
                    params.get("max_tokens") or settings.chat_max_tokens
                )
                response = await client.messages.create(**params)  # chat
    return response
