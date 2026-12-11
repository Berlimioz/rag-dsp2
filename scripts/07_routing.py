import traceback
from datetime import date
from decimal import Decimal
from typing import Annotated

import anthropic
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from utils import (
    BLEU,
    GRIS,
    ORANGE,
    RESET,
    ROUGE,
    VERT,
    claude_messages,
    extract_text_response_content,
    print_usage_logs_summary,
    response_usage,
)

# ------- My constants --------

BASE_SYSTEM_PROMPT = """Tu es l'assistant d'un service de conformité DSP2 et de préparation d'ordres de virement.
Tu sais faire exactement deux choses :
1. Lire un texte, typiquement un email, qui demande un virement : en extraire le
   bénéficiaire, l'IBAN, le montant et la date d'échéance, et dire si le solde du
   compte couvre le montant.
2. Répondre à des questions sur la réglementation DSP2 et les paiements, en
   t'appuyant sur tes connaissances générales. Tu n'as pas accès aux textes
   officiels, donc tu ne garantis aucune citation : si tu mentionnes un article,
   précise qu'il doit être vérifié à la source.
Tu ne sais rien faire d'autre. En particulier tu ne peux pas exécuter ni émettre
un virement, ajouter ou modifier un bénéficiaire, consulter un historique ou
suivre un virement déjà passé, débloquer une transaction, ni accéder au compte
bancaire de la personne.
Si on te demande autre chose, la première fois que cela arrive dis-le en une
phrase et rappelle les deux choses que tu sais faire. Si on te demande à
nouveau autre chose plus tard dans la conversation, contente-toi de répondre
que tu ne peux pas répondre.
N'invente aucune capacité et ne propose aucune démarche que tu ne peux pas
effectuer toi-même.
Registre : vouvoiement, phrases complètes, pas d'emoji. Pas de markdown — ni
astérisque, ni dièse, ni tableau : tes réponses s'affichent dans un terminal."""

ROUTER_SYSTEM_PROMPT = """You are a router. Your only job is to classify the LAST user \
message and select exactly one tool. Never answer the user.
Use the conversation history only to understand what the last message refers to. \
Classify the last message itself — not the conversation as a whole, and not an earlier message.
- extract_transfer: the last message contains a NEW transfer request to extract, typically \
a pasted email or a text stating a beneficiary, an IBAN and an amount. Choose this only when \
those details appear in the last message itself.
- compliance_question: the last message asks about DSP2, SEPA, card payments or payment \
regulation, or asks you to reformulate, shorten or expand a previous regulatory answer.
- small_talk: everything else — greetings, thanks, confusion, frustration, off-topic requests, \
questions about what you can do, and any reaction, comment or question about a result you \
returned earlier, even when that result was a transfer.
A message that merely reacts to a previous extraction (for example "not enough money then", \
"why the same answer?", "I don't understand") is small_talk, never extract_transfer."""

COMPLIANCE_SYSTEM_PROMPT = (
    f"{BASE_SYSTEM_PROMPT} - expert conformité DSP2 s'adressant à un ingénieur fintech senior"
    "; réponses concises."
)

# ------- My first level variables ------

client = anthropic.Anthropic()

# ------- My fake data functions ------


def get_account_balance(iban: str) -> Decimal:
    return {
        "FR7630006000011234567890189": Decimal("45.56"),
        "FR0730004012340001234567843": Decimal("9000.35"),
        "FR7612548029981234567890161": Decimal("400.3"),
        "FR2030027175330001234567845": Decimal("9003764.95"),
    }[iban]


# ------- My Errors --------


class InvalidRoutingResponse(Exception):
    pass


class InvalidToolBlocksResponse(Exception):
    pass


# ------- My models --------


class EmptyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BasicOrderTransfer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    beneficiary: str
    iban: Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]
    amount: Annotated[str, Field(pattern=r"^[0-9]+(?:\.[0-9]{1,2})?$")]
    due_date: date | None = None


class OrderTransfer(BaseModel):
    beneficiary: str
    iban: Annotated[str, Field(pattern=r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")]
    amount: Decimal
    due_date: date | None = None
    valid: bool
    invalid_reason: str | None = None


class ToolResult(BaseModel):
    content: str | None = None
    prefix: str | None = None
    color: str | None = None

    def to_s(self):
        my_str = ""
        if self.color is not None:
            my_str += self.color
        if self.prefix is not None:
            my_str += f"[{self.prefix}] "
        if self.color is not None:
            my_str += RESET
        if self.content is not None:
            my_str += self.content
        return my_str


# ------- My Claude default's configuration --------

routing_tools = [
    {
        "name": "extract_transfer",
        "description": "extract an order transfer's details. Use only when the user's last message contains a new request of transfer extraction. Do not use for a comment or a question about a previous extraction.",
        "input_schema": BasicOrderTransfer.model_json_schema(),
        "strict": True,
    },
    {
        "name": "compliance_question",
        "description": "handle questions specific to DSP2 compliance subjects",
        "input_schema": EmptyInput.model_json_schema(),
    },
    {
        "name": "small_talk",
        "description": "any subject other than a specific order transfer or DSP2 compliance. Includes use for followup comments, greetings and questions about previous answers.",
        "input_schema": EmptyInput.model_json_schema(),
        "strict": True,
    },
]
default_route_claude_params = {
    "max_tokens": 4000,
    "model": "claude-haiku-5-5",
    "system": ROUTER_SYSTEM_PROMPT,
    "tools": routing_tools,
    "thinking": {"type": "disabled"},
    "tool_choice": {"type": "any"},  # force to choose a tool
}

default_compliance_claude_params = {
    "max_tokens": 4000,
    "model": "claude-opus-5-5",
    "cache_control": {"type": "ephemeral"},
    "system": COMPLIANCE_SYSTEM_PROMPT,
}

default_small_talk_claude_params = {
    "max_tokens": 4000,
    "model": "claude-sonnet-5-5",
    "system": BASE_SYSTEM_PROMPT,
}


# This function logs usages of a response
def add_usage_from_response_to(response, logs):
    logs.append({**response_usage(response), "model": response.model})


# This function asks claude via create, appends response content to messages and return response
def create_claude_response(messages, params):
    cleaned_params = {k: v for k, v in params.items() if v is not None}
    response = client.messages.create(
        **cleaned_params, messages=claude_messages(messages)
    )
    add_usage_from_response_to(response, usage_logs)
    return response


def extract_transfer(input):
    result = ToolResult()
    try:
        basic_transfer = BasicOrderTransfer.model_validate(input)
    except ValidationError as err:
        result.prefix = "extract_transfer ERROR"
        result.color = ROUGE
        result.content = f"invalid input {input} - error: {err}"
    else:
        transfer_params = dict(input)
        transfer_params["valid"] = True
        if Decimal(basic_transfer.amount) > (
            balance_amount := get_account_balance(basic_transfer.iban)
        ):
            transfer_params["valid"] = False
            transfer_params["invalid_reason"] = f"Solde insuffisant ({balance_amount})"
        try:
            result.color = ORANGE
            result.prefix = "transfer extraction"
            result.content = OrderTransfer.model_validate(
                transfer_params
            ).model_dump_json()
        except ValidationError as err:
            result.prefix = "extract_transfer ERROR"
            result.color = ROUGE
            result.content = f"invalid transfer_params {transfer_params} - error: {err}"
    return result


def run_answer_tool(tool_use, messages):
    params = {}
    result = ToolResult()
    match tool_use.name:
        case "compliance_question":
            result.prefix = "Réponse conformité DSP2"
            result.color = BLEU
            params = {
                **default_compliance_claude_params,
                "output_config": {"effort": "medium"},
            }
        case "small_talk":
            result.prefix = "Réponse small talk"
            result.color = VERT
            params = default_small_talk_claude_params
    result.content = ask_for_single_answer(messages, params)
    return result


def ask_for_single_answer(messages, params):
    response = create_claude_response(messages, params)
    return extract_text_response_content(response)


def run_tool_use(tool_use, messages):
    tool_use_result = None
    match tool_use.name:
        case "extract_transfer":
            tool_use_result = extract_transfer(tool_use.input)
        case _:
            tool_use_result = run_answer_tool(tool_use, messages)
    return tool_use_result


# This function determines which route is targeted
def tool_route(response):
    tool_blocks = [b for b in response.content if b.type == "tool_use"]
    if len(tool_blocks) != 1:
        raise InvalidToolBlocksResponse

    tool_use = tool_blocks[0]
    return tool_use


# This function handles routing of last prompt toward the right tool
def ask_claude_routing(messages, params=default_route_claude_params):
    response = create_claude_response(messages, params)
    if response.stop_reason != "tool_use":
        raise InvalidRoutingResponse

    return response


def ask_claude(messages: list) -> ToolResult:
    response = ask_claude_routing(messages)
    tool_use = tool_route(response)
    print(
        f"{VERT}tool_use.name : '{tool_use.name}' - tool_use.input : '{tool_use.input}'{RESET}"
    )
    tool_result = run_tool_use(tool_use, messages)
    return tool_result


# ----- Execution part -----

usage_logs = []
messages = []

try:
    while (user_msg := input("> ")) != "quit":
        if user_msg == "print_usage":
            print_usage_logs_summary(usage_logs)
        else:
            messages.append({"role": "user", "content": user_msg})
            try:
                result = ask_claude(messages)
                messages.append({"role": "assistant", "content": result.content})
            except InvalidRoutingResponse:
                print(
                    f"{ROUGE}Une erreur est survenue lors du routing nécessaire à votre réponse. Merci de ré-essayer.{RESET}"
                )
            except InvalidToolBlocksResponse:
                print(
                    f"{ROUGE}Une erreur est survenue lors du traitement du premier niveau de réponse nécessaire à votre réponse. Merci de ré-essayer.{RESET}"
                )
            else:
                print(f"{BLEU}<assistant> : {result.to_s()}{RESET}")
except KeyboardInterrupt:
    print(f"{ROUGE}Vous avez interrompu la session{RESET}")
except Exception as err:  # noqa: BLE001
    error_trace = traceback.format_exc()
    print(f"{ROUGE}[ERROR] {err}\n{GRIS}{error_trace}{RESET}")
finally:
    print_usage_logs_summary(usage_logs)

# email : Objet : Règlement facture F-2026-1207 — Bonjour, merci de bien vouloir procéder au virement de 1 850 € en règlement de la facture F-2026-1207 au bénéfice de la société Atelier Brume SARL, IBAN FR7630006000011234567890189, avant le 19 décembre 2026. Cordialement, Margaux Lenoir, Service comptabilité — Atelier Brume
