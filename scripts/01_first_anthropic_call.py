import anthropic

client = anthropic.Anthropic()
new_message = {"role": "user", "content": "Décris moi la DSP2"}
print(f'<{new_message["role"]}> : "{new_message["content"]}"')
response = client.messages.create(
    max_tokens=4000, model="claude-sonnet-5", messages=[new_message]
)
print("\n--- Response ---")
text_blocks = [b for b in response.content if b.type == "text"]
for b in text_blocks:
    print(b.text)

input_tokens_nb = response.usage.input_tokens
output_tokens_nb = response.usage.output_tokens

print(
    f"---------\n\nInput tokens: {input_tokens_nb}\n"
    f"Output tokens: {output_tokens_nb}"
    f"\nStop reason: {response.stop_reason}"
)
model_cost = 0.000005 * input_tokens_nb + 0.000025 * output_tokens_nb

print(f"Cost: {model_cost:.4f} $")
