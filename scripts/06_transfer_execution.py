from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Annotated

import anthropic
from pydantic import BaseModel, Field
from utils import (
    BLEU,
    GRIS,
    RESET,
    claude_messages,
    extract_text_response_content,
    print_messages_summary,
    print_usage,
    response_usage,
)

# - Une fonction locale get_account_balance(iban: str) -> Decimal — un simple dict de 2-3 comptes fictifs en guise de « base ».
# - Le paramètre tools= de l'appel : une liste de dicts {name, description, input_schema}. input_schema est du JSON Schema — tu connais déjà la manœuvre : un BaseModel + model_json_schema(), même source de vérité unique qu'au 05.
# - La boucle : tant que response.stop_reason == "tool_use", tu cherches les blocs type == "tool_use" dans response.content (ils portent id, name, input), tu exécutes TA fonction localement, et tu renvoies le résultat dans un message role: "user" dont le content est [{"type": "tool_result", "tool_use_id": <l'id du bloc>, "content": <ton résultat en str>}]. Tu sors de la boucle sur end_turn.
# - ⚠️ Le message assistant intermédiaire (celui qui contient le bloc tool_use) doit être rejoué dans l'historique du 2ᵉ appel, sinon l'API refuse le tool_result orphelin.
# - Comptabilité par appel comme dans tes fichiers 03-05, pour vérifier ta prédiction 2b par la mesure.
# - Cas de test : un virement qui passe (solde suffisant) et un qui ne passe pas — vérifie que la réponse finale du modèle reflète bien ce que TA fonction a renvoyé, pas une invention.

client = anthropic.Anthropic()
messages = []
my_prompt = (
    "expert conformité DSP2 s'adressant à une ingénieure fintech senior"
    "; réponses concises ; citer les articles de la directive."
)


class InvalidTransferEnum(str, Enum):
    insufficient_balance = "Solde insuffisant"


class TransferOrder(BaseModel):
    beneficiary: str
    iban: str
    amount: Decimal
    due_date: date | None = None
    valid: bool
    invalid_reason: InvalidTransferEnum | None = None


class ValidatableTransferOrder(BaseModel):
    iban: str
    amount: Decimal


IbanField = Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]


class Iban(BaseModel):
    iban: IbanField


claude_tools = [
    {
        "name": "balance",
        "description": "get current balance for given iban",
        "input_schema": Iban.model_json_schema(),
    },
    {
        "name": "valid_transfer",
        "description": "returns if the current transfer order is valid",
        "input_schema": ValidatableTransferOrder.model_json_schema(),
    },
]


def handle_tool_response(response, max_tokens, sys_prompt=my_prompt):
    while response.stop_reason == "tool_use":
        append_response_message(response, block_type="tool_use")
        tool_blocks = [b for b in response.content if b.type == "tool_use"]
        tool_uses = []
        for tool_use in tool_blocks:
            tool_use_id, tool_use_name, tool_use_input = (
                tool_use.id,
                tool_use.name,
                tool_use.input,
            )
            match tool_use_name:
                case "balance":
                    iban = Iban.model_validate(tool_use_input)
                    tool_result = str(get_account_balance(iban=iban.iban))
                case "valid_transfer":
                    vto = ValidatableTransferOrder.model_validate(tool_use_input)
                    balance = get_account_balance(vto.iban)
                    tool_result = (
                        "Oui" if (balance >= vto.amount) else "Non - solde insuffisant"
                    )
                case _:
                    tool_result = "unknown tool"
            tool_uses.append(
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": tool_result,
                }
            )
        response = send_claude_message(
            {"role": "user", "content": tool_uses},
            max_tokens=max_tokens,
            sys_prompt=sys_prompt,
        )
    return response


def send_claude_message(message, max_tokens=4000, sys_prompt=my_prompt):
    messages.append(message)
    response = ask_claude(messages=claude_messages(messages))
    if response.stop_reason == "tool_use":
        response = handle_tool_response(response, max_tokens, sys_prompt=sys_prompt)
    else:
        append_response_message(response, block_type="text")
    return response


def append_response_message(response, block_type="text"):
    new_message = {
        "role": "assistant",
        "content": extract_text_response_content(response)
        if block_type == "text"
        else response.content,
        "usage": response_usage(response),
        "parsed_output": response.parsed_output,
    }
    messages.append(new_message)


def ask_claude(
    messages,
    system=my_prompt,
    max_tokens=4000,
    model="claude-sonnet-5",
    output_format=TransferOrder,
    tools=claude_tools,
    role="assistant",
):
    with client.messages.stream(
        system=system,
        max_tokens=max_tokens,
        model=model,
        output_format=output_format,
        tools=tools,
        messages=messages,
    ) as stream:
        print(f"{BLEU}<{role}> :{RESET}", end="", flush=True)
        for text in stream.text_stream:
            print(f"{GRIS}{text}{RESET}", end="", flush=True)
        print()
        response = stream.get_final_message()
    print_usage(response)
    return response


def get_account_balance(iban: str) -> Decimal:
    return {
        "FR7630006000011234567890189": Decimal("45.56"),
        "FR0730004012340001234567843": Decimal("9000.35"),
        "FR7612548029981234567890161": Decimal("400.3"),
        "FR2030027175330001234567845": Decimal("9003764.95"),
    }[iban]


email = """Objet : Règlement facture F-2026-1142

Bonjour,

Merci de procéder au virement de 1 850,00 € en règlement de la
facture F-2026-1142 au bénéfice de la société Atelier Brume SARL,
sur le compte suivant :

IBAN : FR7630006000011234567890189

Le paiement doit être effectué avant le 15 décembre 2026.

Cordialement,
Margaux Lenoir
Service comptabilité — Atelier Brume
"""
try:
    send_claude_message({"role": "user", "content": email})
finally:
    print_messages_summary(messages)

print("\n --- Merci pour votre passage !")
