import requests


BASE_URL = "http://127.0.0.1:8000"


def test_root():
    response = requests.get(
        f"{BASE_URL}/",
        timeout=10,
    )

    assert response.status_code == 200

    data = response.json()

    assert "message" in data

    print("Test GET / réussi.")


def test_ask():
    payload = {
        "question": "Je cherche une exposition à Paris."
    }

    response = requests.post(
        f"{BASE_URL}/ask",
        json=payload,
        timeout=60,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == payload["question"]
    assert isinstance(data["answer"], str)
    assert len(data["answer"]) > 0
    assert isinstance(data["sources"], list)
    assert len(data["sources"]) > 0
    assert "response_time_ms" in data

    print("Test POST /ask réussi.")
    print(f"Temps de réponse : {data['response_time_ms']} ms")
    print(f"Nombre de sources : {len(data['sources'])}")


def test_empty_question():
    payload = {
        "question": "   "
    }

    response = requests.post(
        f"{BASE_URL}/ask",
        json=payload,
        timeout=10,
    )

    assert response.status_code == 400

    print("Test question vide réussi.")


def main():
    print("Démarrage des tests fonctionnels de l'API...\n")

    test_root()
    test_ask()
    test_empty_question()

    print("\nTous les tests fonctionnels sont réussis.")


if __name__ == "__main__":
    main()