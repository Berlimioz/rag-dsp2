from decimal import Decimal

from rag_dsp2.schemas.usage import RequestUsage

MODEL_COSTS = {
    "claude-opus-5": {"input": Decimal("0.000005"), "output": Decimal("0.000025")},
    "claude-opus-5-5": {"input": Decimal("0.000004"), "output": Decimal("0.000020")},
    "claude-sonnet-5": {"input": Decimal("0.000002"), "output": Decimal("0.000010")},
    "claude-sonnet-5-5": {"input": Decimal("0.000002"), "output": Decimal("0.000010")},
    "claude-haiku-5-5": {
        "input": Decimal("0.0000001"),
        "output": Decimal("0.0000005"),
    },  #  jusqu'à 100 000 tokens d'entrée, puis 0,50 $ / 2,50 $ au-delà
}

CACHE_WRITE_FACTOR = Decimal(
    "1.25"
)  # 1.25 = default TTL (5 min). Upgrade to 2.00 if someday we write ttl: "1h" in a cache_control.
CACHE_READ_FACTOR = Decimal("0.10")


def response_usage(response) -> RequestUsage:
    input_tokens_nb = response.usage.input_tokens
    output_tokens_nb = response.usage.output_tokens
    response_costs = MODEL_COSTS.get(model := response.model)
    cache_creation_input_tokens = response.usage.cache_creation_input_tokens
    cache_read_input_tokens = response.usage.cache_read_input_tokens
    if (
        response_costs != None
        and (input_cost := response_costs.get("input")) != None
        and (output_cost := response_costs.get("output")) != None
    ):
        model_cost = input_cost * input_tokens_nb + output_cost * output_tokens_nb
        if cache_creation_input_tokens is not None:
            model_cost += input_cost * CACHE_WRITE_FACTOR * cache_creation_input_tokens
        if cache_read_input_tokens is not None:
            model_cost += input_cost * CACHE_READ_FACTOR * cache_read_input_tokens
    else:
        model_cost = "UNKNOWN"
    return RequestUsage(
        input_tokens=input_tokens_nb,
        output_tokens=output_tokens_nb,
        cache_creation_input_tokens=cache_creation_input_tokens,
        cache_read_input_tokens=cache_read_input_tokens,
        model=model,
        cost=model_cost,
    )
