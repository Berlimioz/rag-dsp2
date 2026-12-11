import anthropic

client = anthropic.Anthropic()
messages = []
my_prompt = (
    "expert conformité DSP2 s'adressant à une ingénieure fintech senior"
    "; réponses concises ; citer les articles de la directive."
)

BLEU, VERT, ROUGE = "\033[94m", "\033[92m", "\033[91m"
GRIS, RESET = "\033[90m", "\033[0m"


def send_claude_message(message, max_tokens=4000, sys_prompt=my_prompt):
    messages.append(message)
    response = client.messages.create(
        system=sys_prompt,
        max_tokens=max_tokens,
        model="claude-sonnet-5",
        messages=[{"role": m["role"], "content": m["content"]} for m in messages],
    )
    new_message = {
        "role": "assistant",
        "content": extract_response_content(response),
        "usage": response_usage(response),
    }
    messages.append(new_message)
    print_message(new_message)
    print_usage(response)


def extract_response_content(response):
    response_content = ""
    text_blocks = [b for b in response.content if b.type == "text"]
    for b in text_blocks:
        response_content += b.text
    return response_content


def response_usage(response):
    input_tokens_nb = response.usage.input_tokens
    output_tokens_nb = response.usage.output_tokens
    model_cost = 0.000003 * input_tokens_nb + 0.000015 * output_tokens_nb
    return {
        "input_tokens": input_tokens_nb,
        "output_tokens": output_tokens_nb,
        "cost": model_cost,
    }


def print_usage(response):
    usage = response_usage(response)
    intokmsg = f"Input tokens: {usage['input_tokens']}"
    outtokmsg = f"Output tokens: {usage['output_tokens']}"
    stopres = f"Stop reason: {response.stop_reason}"
    print(f"{BLEU}--- USAGE ---{intokmsg}\n{outtokmsg}\n{stopres}\n-----")
    print(f"{ROUGE}Cost: {usage['cost']:.4f} ${RESET}")


def print_message(message):
    print(f"{BLEU}<{message['role']}> : {GRIS}{message['content']}{RESET}")


def print_messages_summary():
    print(f"{VERT}*** Bilan de la session ***")
    for m in messages:
        if (u := m.get("usage")) is not None:
            print(
                f"- input_tokens : {u['input_tokens']}"
                f"- output_tokens : {u['output_tokens']}"
                f"- coût : {u['cost']}"
            )

    present_usage = lambda m: m.get("usage") is not None
    usage_messages = [m["usage"]["cost"] for m in messages if present_usage(m)]
    total_cost = sum(usage_messages)
    print(f"Coût total de la session : {total_cost:.4f} ${RESET}")


try:
    while (user_msg := input("> ")) != "quit":
        send_claude_message({"role": "user", "content": user_msg})
except KeyboardInterrupt:
    print("Session interrompue par un Ctrl-C")

print_messages_summary()


print("\n --- Merci pour votre passage !")
