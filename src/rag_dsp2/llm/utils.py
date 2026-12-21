from anthropic.types import Message as AnthropicMessage


def extract_response_text_content(response: AnthropicMessage) -> str:
    response_content = ""
    text_blocks = [b for b in response.content if b.type == "text"]
    for b in text_blocks:
        response_content += b.text
    return response_content


def claude_text_message_content(txt: str) -> dict:
    return {"type": "text", "text": txt}
