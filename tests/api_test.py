import os

import pytest
import requests


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
REQUEST_TIMEOUT = 60


@pytest.fixture(scope="session", autouse=True)
def check_api_is_available() -> None:
    """Interrompt clairement les tests si l'API n'est pas démarrée."""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
    except requests.RequestException as exc:
        pytest.fail(
            f"L'API est inaccessible à l'adresse {BASE_URL}. "
            "Démarre-la avant de lancer pytest. "
            f"Détail : {exc}"
        )

    assert response.status_code == 200, (
        f"L'API répond, mais GET / retourne {response.status_code} "
        f"au lieu de 200. Réponse : {response.text}"
    )


def test_root_returns_success_message() -> None:
    """GET / doit confirmer que l'API fonctionne."""
    response = requests.get(f"{BASE_URL}/", timeout=10)

    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, dict)
    assert "message" in data
    assert isinstance(data["message"], str)
    assert data["message"].strip()


def test_ask_returns_answer_sources_and_response_time() -> None:
    """POST /ask doit retourner une réponse exploitable et ses sources."""
    payload = {"question": "Je cherche une exposition à Paris."}

    response = requests.post(
        f"{BASE_URL}/ask",
        json=payload,
        timeout=REQUEST_TIMEOUT,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert isinstance(data, dict)
    assert data.get("question") == payload["question"]

    assert "answer" in data
    assert isinstance(data["answer"], str)
    assert data["answer"].strip()

    assert "sources" in data
    assert isinstance(data["sources"], list)
    assert len(data["sources"]) > 0

    assert "response_time_ms" in data
    assert isinstance(data["response_time_ms"], (int, float))
    assert data["response_time_ms"] >= 0


@pytest.mark.parametrize(
    "invalid_question",
    [
        "",
        " ",
        "   ",
        "\n\t",
    ],
)
def test_ask_rejects_empty_question(invalid_question: str) -> None:
    """POST /ask doit refuser les questions vides ou composées d'espaces."""
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"question": invalid_question},
        timeout=10,
    )

    assert response.status_code == 400, response.text


def test_ask_rejects_missing_question_field() -> None:
    """POST /ask doit refuser un corps JSON sans champ question."""
    response = requests.post(
        f"{BASE_URL}/ask",
        json={},
        timeout=10,
    )

    assert response.status_code in {400, 422}, response.text


def test_ask_rejects_invalid_json_type() -> None:
    """POST /ask doit refuser une question qui n'est pas une chaîne."""
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"question": ["exposition", "Paris"]},
        timeout=10,
    )

    assert response.status_code in {400, 422}, response.text
    
def test_health_endpoint():
    response = requests.get(
        f"{BASE_URL}/health",
        timeout=10,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] in ["healthy", "degraded"]
    assert data["api"] == "available"
    assert "vectorstore" in data


def test_metadata_endpoint():
    response = requests.get(
        f"{BASE_URL}/metadata",
        timeout=10,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["application"] == "RAG Cultural Events API"
    assert data["embedding_model"] == "mistral-embed"
    assert data["vectorstore"] == "FAISS"
    assert "endpoints" in data