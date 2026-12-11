"""Tests de l'API DSP2.

Lancer : uv run pytest -q
"""

import pytest
from fastapi.testclient import TestClient

from rag_dsp2.main import app


# --- Fixture : l'équivalent d'un `let` RSpec. --------------------------------
# Tout test qui déclare un paramètre nommé `client` reçoit ce que cette
# fonction renvoie. L'injection se fait PAR LE NOM du paramètre — c'est la
# partie qui surprend quand on vient de RSpec.
@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


post_document_path = "/v1/documents"

# Un document valide, réutilisé par tous les tests. Les cas invalides partent
# de celui-ci et ne remplacent qu'un seul champ.
VALID_DOCUMENT = {
    "title": "DSP2 article 97",
    "text": "A" * 60,
    "reference": "DSP2-art-97",
    "publication_date": "2015-11-25",
}


def test_health_repond_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_valid_document(client):
    """POST /documents avec VALID_DOCUMENT doit répondre 201.

    Vérifier aussi le corps renvoyé : il contient `id`, `title` et
    `reference`, et il ne contient PAS `text` — c'est le filtrage opéré
    par DocumentOut, celui qu'on a constaté tout à l'heure.

    Indice : `assert "text" not in response.json()`.
    """
    response = client.post(post_document_path, json=VALID_DOCUMENT)
    assert response.status_code == 201
    assert "text" not in response.json()
    assert response.json()["title"] == VALID_DOCUMENT["title"]


@pytest.mark.parametrize(
    ("field", "value", "expected_type"),
    [
        ("reference", "invalidreference", "string_pattern_mismatch"),
        ("text", "toosmall", "string_too_short"),
    ],
)
def test_invalid_field_is_rejected(client, field, value, expected_type):
    response = client.post(post_document_path, json={**VALID_DOCUMENT, field: value})
    content = response.json()
    assert response.status_code == 422
    assert content["detail"][0]["type"] == expected_type
    assert content["detail"][0]["loc"] == ["body", field]


def test_publication_date_est_facultative(client):
    """Omettre `publication_date` doit quand même répondre 201.

    Indice pour fabriquer un dictionnaire privé d'une clé :
    `{k: v for k, v in VALID_DOCUMENT.items() if k != "publication_date"}`
    """
    docin = {k: v for k, v in VALID_DOCUMENT.items() if k != "publication_date"}
    response = client.post(post_document_path, json=docin)
    assert response.status_code == 201
