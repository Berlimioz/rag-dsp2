import anthropic

client = anthropic.Anthropic()
messages = []

my_prompt = (
    "expert conformité DSP2 s'adressant à une ingénieure fintech senior"
    "; réponses concises ; citer les articles de la directive."
)


def send_claude_message(message, max_tokens=4000, sys_prompt=my_prompt):
    messages.append(message)
    print_message(message)
    response = client.messages.create(
        system=sys_prompt,
        max_tokens=max_tokens,
        model="claude-sonnet-5",
        messages=messages,
    )
    new_message = {"role": "assistant", "content": extract_response_content(response)}
    messages.append(new_message)
    print_message(new_message)
    print_usage(response)


def extract_response_content(response):
    response_content = ""
    text_blocks = [b for b in response.content if b.type == "text"]
    for b in text_blocks:
        response_content += b.text
    return response_content


def print_usage(response):
    input_tokens_nb = response.usage.input_tokens
    output_tokens_nb = response.usage.output_tokens
    print(
        f"--- USAGE ---Input tokens: {input_tokens_nb}\n"
        f"Output tokens: {output_tokens_nb}\n"
        f"Stop reason: {response.stop_reason}\n-----"
    )
    model_cost = 0.000003 * input_tokens_nb + 0.000015 * output_tokens_nb
    print(f"Cost: {model_cost:.4f} $")


def print_message(message):
    print(f"<{message['role']}> : {message['content']}")


send_claude_message({"role": "user", "content": "Décris moi la DSP2 ?"})
send_claude_message(
    {
        "role": "user",
        "content": "Et quelles sont les sanctions en cas de non-conformité ?",
    }
)
