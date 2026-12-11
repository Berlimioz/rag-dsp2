import re
from datetime import date
from decimal import Decimal

import anthropic
from pydantic import BaseModel, ValidationError

client = anthropic.Anthropic()
messages = []
my_prompt = (
    "expert conformité DSP2 s'adressant à une ingénieure fintech senior"
    "; réponses concises ; citer les articles de la directive."
)

BLEU, VERT, ROUGE = "\033[94m", "\033[92m", "\033[91m"
GRIS, RESET = "\033[90m", "\033[0m"


def claude_messages():
    return [{"role": m["role"], "content": m["content"]} for m in messages]


def send_claude_message(message, max_tokens=4000, sys_prompt=my_prompt):
    messages.append(message)
    response = get_messages_response(max_tokens, sys_prompt=sys_prompt)
    new_message = {
        "role": "assistant",
        "content": extract_response_content(response),
        "usage": response_usage(response),
        "parsed_output": response.parsed_output,
    }
    messages.append(new_message)
    print_usage(response)


def get_messages_response(max_tokens, sys_prompt=my_prompt):
    with client.messages.stream(
        system=sys_prompt,
        max_tokens=max_tokens,
        model="claude-sonnet-5",
        messages=claude_messages(),
        output_format=TransferOrder,
    ) as stream:
        print(f"{BLEU}<assistant> :{RESET}", end="", flush=True)
        for text in stream.text_stream:
            print(f"{GRIS}{text}{RESET}", end="", flush=True)
        print()
        response = stream.get_final_message()
    return response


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
    print(
        f"{BLEU}--- USAGE ---Input tokens: {usage['input_tokens']}"
        f"\nOutput tokens: {usage['output_tokens']}\n"
        f"Stop reason: {response.stop_reason}\n-----"
    )
    print(f"{ROUGE}Cost: {usage['cost']:.4f} ${RESET}")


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


class TransferOrder(BaseModel):
    beneficiary: str
    iban: str
    amount: Decimal
    due_date: date | None = None


transfer_order_prompt = (
    f"Extrait du texte envoyé les informations suivantes : "
    f" montant, bénéficiaire, iban et échéance, et renvoie uniquement une "
    f"réponse brute json répondant à ce format spécifique : {TransferOrder.model_json_schema()}, "
    "n'entoure ce json d'aucun autre caractère, ta réponse doit commencer par { et se terminer par }"
)


email1 = """Objet : Virement fournisseur à effectuer avant vendredi

Bonjour,

Pour faire suite à notre échange téléphonique de ce matin, merci de bien
vouloir procéder au virement suivant :

Bénéficiaire : SARL Dupont & Fils
IBAN : FR76 3000 6000 0112 3456 7890 189
Montant : 1 250,50 € (mille deux cent cinquante euros et cinquante centimes)

Le règlement correspond à la facture n°2026-0342. Idéalement avant le
vendredi 12 décembre, leur comptable relance tous les jours...

Merci d'avance,
Sophie
Service comptabilité
"""

email2 = """Objet : RE: facture prestation audit Q4

Bonjour,

Le dossier est validé côté direction. Vous pouvez régler Maître Lenoir
pour sa prestation d'audit de conformité.

Les coordonnées : IBAN FR14 2004 1010 0505 0001 3M02 606, au nom de
Cabinet Lenoir Conseil. Le montant convenu est de 4 800 euros TTC.

Pas d'urgence particulière de leur côté.

Bien cordialement,
Marc
"""

email = email2

send_claude_message(
    {"role": "user", "content": email}, sys_prompt=transfer_order_prompt
)
max_retry = 3


def handle_validation(retry=0, max_retry=max_retry):
    validated_object = None
    try:
        last_response_content = re.search(
            r"^(?:```json)?(?:\n)?(.*)(?:\n)?(?:```)?$", messages[-1]["content"]
        ).group(1)
        validated_object = TransferOrder.model_validate_json(last_response_content)
    except ValidationError as err:
        if retry < max_retry:
            print(f"Automatic retry {retry + 1}:")
            send_claude_message(
                {
                    "role": "user",
                    "content": f"Ta réponse lève une erreur : {err}, corrige et renvoie moi ce que je demande",
                },
                sys_prompt=transfer_order_prompt,
            )
            validated_object = handle_validation(retry=retry + 1)
        else:
            print("Too many retries, sorry it failed...")
    return validated_object


validated_object = handle_validation()
if validated_object is not None:
    print(f"{VERT}Réponse finale : {validated_object}")
