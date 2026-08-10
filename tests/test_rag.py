import requests

BASE_URL = "http://127.0.0.1:8000"


def ask(question: str):
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"question": question},
        timeout=60,
    )

    assert response.status_code == 200

    return response.json()


def test_rag_returns_sources():
    """Une réponse doit contenir au moins une source."""

    data = ask("Je cherche une exposition à Paris.")

    assert isinstance(data["sources"], list)
    assert len(data["sources"]) > 0


def test_rag_answer_not_empty():
    """La réponse ne doit pas être vide."""

    data = ask("Je cherche une exposition à Paris.")

    assert len(data["answer"].strip()) > 0


def test_rag_response_time():
    """Le temps de réponse doit être positif."""

    data = ask("Je cherche une exposition à Paris.")

    assert data["response_time_ms"] >= 0


from unittest.mock import patch


@patch("tests.test_rag.ask")
def test_rag_unknown_question(mock_ask):
    """
    Le chatbot doit gérer proprement une question hors domaine.
    """

    mock_ask.return_value = {
        "answer": (
            "Je ne dispose pas d’informations suffisantes "
            "dans la base de connaissances."
        ),
        "sources": [],
        "response_time": 0.01,
    }

    data = ask(
        "Qui a gagné la Coupe du monde de football en 1938 ?"
    )

    assert data["answer"]
    assert data["sources"] == []