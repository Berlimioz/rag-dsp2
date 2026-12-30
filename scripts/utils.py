import json
from pathlib import Path

BLEU, VERT, ROUGE = "\033[94m", "\033[92m", "\033[91m"
GRIS, ORANGE, RESET = "\033[90m", "\033[38;5;208m", "\033[0m"

MODEL_COSTS = {
    "claude-opus-5": {"input": 0.000005, "output": 0.000025},
    "claude-opus-5-5": {"input": 0.000004, "output": 0.000020},
    "claude-sonnet-5": {"input": 0.000002, "output": 0.000010},
    "claude-sonnet-5-5": {"input": 0.000002, "output": 0.000010},
    "claude-haiku-5-5": {
        "input": 0.0000001,
        "output": 0.0000005,
    },  #  jusqu'à 100 000 tokens d'entrée, puis 0,50 $ / 2,50 $ au-delà
}

CACHE_WRITE_FACTOR = 1.25  # 1.25 = default TTL (5 min). Upgrade to 2.00 if someday we write ttl: "1h" in a cache_control.
CACHE_READ_FACTOR = 0.10


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = PROJECT_ROOT / "eval"


def claude_messages(messages):
    return [{"role": m["role"], "content": m["content"]} for m in messages]


def response_usage(response):
    input_tokens_nb = response.usage.input_tokens
    output_tokens_nb = response.usage.output_tokens
    response_costs = MODEL_COSTS.get(response.model)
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
    return {
        "input_tokens": input_tokens_nb,
        "output_tokens": output_tokens_nb,
        "cache_creation_input_tokens": cache_creation_input_tokens,
        "cache_read_input_tokens": cache_read_input_tokens,
        "cost": model_cost,
    }


def display_usage_cost(usage_cost, unknown_label="Inconnu"):
    return unknown_label if usage_cost == "UNKNOWN" else f"{usage_cost:.4f}"


def print_usage(response):
    usage = response_usage(response)
    print(
        f"{BLEU}--- USAGE ---Input tokens: {usage['input_tokens']}"
        f"\nOutput tokens: {usage['output_tokens']}\n"
        f"Stop reason: {response.stop_reason}\n-----"
    )
    print(f"{ROUGE}Cost: {display_usage_cost(usage['cost'])} ${RESET}")


def print_messages_summary(messages):
    print(f"{VERT}*** Bilan de la session ***")
    for m in messages:
        if (u := m.get("usage")) is not None:
            print(
                f"- input_tokens : {u['input_tokens']}"
                f" - output_tokens : {u['output_tokens']}"
                f" - modèle : {m.get('model')}"
                f" - coût : {display_usage_cost(u['cost'])}"
            )
    present_usage = lambda m: m.get("usage") is not None
    usage_messages = [m["usage"]["cost"] for m in messages if present_usage(m)]
    with_cost_usage_messages = [c for c in usage_messages if c != "UNKNOWN"]
    total_cost = sum(with_cost_usage_messages)
    warning = ""
    if (unknown_cost_nb := len(usage_messages) - len(with_cost_usage_messages)) > 0:
        warning = f" {ROUGE}(Attention : {unknown_cost_nb} requête{'s' if (unknown_cost_nb > 1) else ''} au coût inconnu)"
    print(f"Coût total de la session : {total_cost:.4f} ${warning}{RESET}")


def print_usage_logs_summary(usage_logs):
    print(f"{BLEU}*** Bilan de la session ***{VERT}")
    for log in usage_logs:
        print(
            f"- input_tokens : {log.get('input_tokens'):5}"
            f" - cache_creation_input_tokens : {log.get('cache_creation_input_tokens'):5}"
            f" - cache_read_input_tokens : {log.get('cache_read_input_tokens'):5}"
            f" - output_tokens : {log.get('output_tokens'):5}"
            f" - modèle : {log.get('model')}"
            f" - coût : {display_usage_cost(log.get('cost'))}"
        )
    with_cost_usage_logs = [c["cost"] for c in usage_logs if c["cost"] != "UNKNOWN"]
    total_cost = sum(with_cost_usage_logs)
    warning = ""
    if (unknown_cost_nb := len(usage_logs) - len(with_cost_usage_logs)) > 0:
        warning = f" {ROUGE}(Attention : {unknown_cost_nb} requête{'s' if (unknown_cost_nb > 1) else ''} au coût inconnu)"
    print(f"{BLEU}Coût total de la session : {total_cost:.4f} ${warning}{RESET}")


def extract_text_response_content(response):
    response_content = ""
    blocks = [b for b in response.content if b.type == "text"]
    for b in blocks:
        response_content += b.text
    return response_content


def eval_path(filename) -> Path:
    return EVAL_DIR / filename


def create_file_and_parents(filepath):
    filepath.parent.mkdir(parents=True, exist_ok=True)
    filepath.touch()


def load_json_from_file(filepath: Path, none_create: bool | None = False):
    file_json = None
    if not (filepath.exists() and filepath.stat().st_size == 0):
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                file_json = json.load(file)
        except FileNotFoundError as err:
            if none_create:
                create_file_and_parents(filepath)
            else:
                raise err  # noqa: TRY201
    return file_json


def save_json_to_file(filepath: Path, data):
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
