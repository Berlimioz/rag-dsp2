from decimal import Decimal

from anthropic import (
    APIConnectionError,
    APITimeoutError,
    InternalServerError,
    RateLimitError,
)
from pydantic import ValidationError

from rag_dsp2.core.config import Settings
from rag_dsp2.llm.client import LLMClient
from rag_dsp2.llm.costs import response_usage
from rag_dsp2.schemas.transfer import (
    ExtractIn,
    ExtractOut,
    ExtractResult,
    InvalidReason,
    RequestUsage,
    TransferOrder,
)
from rag_dsp2.services.errors import LLMRateLimited, LLMTimeout, LLMUnavailable


async def extract_transfer(input: ExtractIn, client: LLMClient, settings: Settings) -> ExtractResult:
    messages = [{'role': 'user', 'content': input.raw_text}]
    usages = []
    response = await ask_claude(messages, usages=usages, client=client, settings=settings)
    extract_result = ExtractResult(usage=usages)
    try:
        extract_out = await extract_out_from(response, messages, usages, client=client, settings=settings)
        extract_result.transfer_order = extract_out_to_transfer(extract_out)
    except ExtractionError as err:
        extract_result.fail_reason = err.message
    return extract_result

async def ask_claude(messages, usages: list[RequestUsage], client: LLMClient, settings: Settings):
    response = None
    try:
        response = await client.messages.parse(
                        system="Tu es un expert en conformité DSP2 capable d'extraire depuis un texte les éléments correspondant à un virement",
                        max_tokens=settings.extraction_max_tokens,
                        model=settings.extraction_model,
                        messages=messages,
                        output_format=ExtractOut
                    )
    except RateLimitError as err:
        raise LLMRateLimited(err.message, err.response.headers.get('retry-after'))
    except APITimeoutError as err:
        raise LLMTimeout(err.message)
    except APIConnectionError as err:
        raise LLMUnavailable(err.message)
    except InternalServerError as err:
        raise LLMUnavailable(err.message)
    append_response_content_to(response, messages)
    append_response_usage_to(response, usages)
    return response

async def extract_out_from(response, messages, usages, client, settings, retry=0, max_retry=3) -> ExtractOut:
    extract_out = None
    try:
        extract_out = response.parsed_output
    except ValidationError as err:
        if(retry < max_retry):
            print(f"Automatic retry {retry + 1}:")
            messages.append({'role': 'user', 'content': f"Ta réponse lève une erreur : {err}, corrige et renvoie moi ce que je demande"})
            response = await ask_claude(messages, usages=usages, client=client, settings=settings)
            extract_out = await extract_out_from(response, messages, usages, client, settings, retry=retry + 1, max_retry=max_retry)
        else:
            raise ExtractionError("Too many tries ({max_retry}) : The agent could not extract a transfer from the given input")
    return extract_out

def extract_response_content(response) -> str:
    response_content = ""
    text_blocks = [b for b in response.content if b.type == 'text']
    for b in text_blocks:
        response_content += b.text
    return response_content

def append_response_content_to(response, m_list):
    return m_list.append(extract_response_content(response))

def append_response_usage_to(response, u_list):
    u_list.append(response_usage(response))

def extract_out_to_transfer(extract_out: ExtractOut) -> TransferOrder:
    valid = True
    invalid_reason = None
    iban = extract_out.iban
    amount = extract_out.amount
    current_balance = get_account_balance(iban)
    if(amount > current_balance):
        valid = False
        invalid_reason = InvalidReason.INSUFFICIENT_BALANCE
    return TransferOrder(
            beneficiary=extract_out.beneficiary,
            iban=iban,
            amount=amount,
            due_date=extract_out.due_date,
            valid=valid,
            invalid_reason=invalid_reason
        )

def get_account_balance(iban: str) -> Decimal:
    return {
        "FR7630006000011234567890189": Decimal('45.56'),
        "FR0730004012340001234567843": Decimal('9000.35'),
        "FR7612548029981234567890161": Decimal('400.3'),
        "FR2030027175330001234567845": Decimal('9003764.95')
    }[iban]

class ExtractionError(Exception):
    pass
