
BLEU, VERT, ROUGE = "\033[94m", "\033[92m", "\033[91m"
GRIS, RESET = "\033[90m", "\033[0m"

def claude_messages(messages):
    return [{'role': m['role'], 'content': m['content']} for m in messages]

def response_usage(response):
    input_tokens_nb=response.usage.input_tokens
    output_tokens_nb=response.usage.output_tokens
    model_cost = 0.000003*input_tokens_nb + 0.000015*output_tokens_nb
    return {
        "input_tokens": input_tokens_nb,
        "output_tokens": output_tokens_nb,
        "cost": model_cost
    }

def print_usage(response):
    usage = response_usage(response)
    print(f"{BLEU}--- USAGE ---Input tokens: {usage["input_tokens"]}" \
    f"\nOutput tokens: {usage["output_tokens"]}\n" \
    f"Stop reason: {response.stop_reason}\n-----")
    print(f"{ROUGE}Cost: {usage["cost"]:.4f} ${RESET}")

def print_messages_summary(messages):
    print(f"{VERT}*** Bilan de la session ***")
    for m in messages:
        if (u := m.get("usage")) is not None:
            print(f"- input_tokens : {u['input_tokens']}" \
            f" - output_tokens : {u['output_tokens']}" \
            f" - coût : {u['cost']:.4f}")
    present_usage = lambda m: m.get("usage") is not None
    usage_messages = [m["usage"]["cost"] for m in messages if present_usage(m)]
    total_cost = sum(usage_messages)
    print(f"Coût total de la session : {total_cost:.4f} ${RESET}")

def extract_text_response_content(response):
    response_content = ""
    blocks = [b for b in response.content if b.type == 'text']
    for b in blocks:
        response_content += b.text
    return response_content
