from fastapi.testclient import TestClient
from types import SimpleNamespace
from unittest.mock import Mock

from app import main

client = TestClient(main.app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_company_detection():
    response = client.post(
        "/companies",
        json={"text": "Reliance Industries reported higher profits."}
    )

    assert response.status_code == 200

    companies = response.json()

    assert any(
        company["symbol"] == "RELIANCE.NS"
        for company in companies
    )


def test_unknown_company():
    response = client.post(
        "/companies",
        json={"text": "The weather is pleasant today."}
    )

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_prediction():
    response = client.post(
        "/predict",
        json={}
    )

    assert response.status_code == 422


def test_prediction(monkeypatch):

    fake_ml_model = SimpleNamespace(
        predict=lambda texts: ["positive"]
    )

    fake_finbert = lambda *args, **kwargs: [
        {"label": "positive", "score": 0.95}
    ]

    fake_save = Mock()

    monkeypatch.setattr(main, "ml_model", fake_ml_model)
    monkeypatch.setattr(main, "finbert", fake_finbert)
    monkeypatch.setattr(main, "save_prediction", fake_save)

    response = client.post(
        "/predict",
        json={"text": "The company reported strong profits."}
    )

    assert response.status_code == 200

    result = response.json()

    assert result["ml_sentiment"] == "positive"
    assert result["finbert_sentiment"] == "positive"
    assert 0 <= result["confidence"] <= 1

    fake_save.assert_called_once()


def test_history(monkeypatch):

    monkeypatch.setattr(main, "get_history", lambda: [])

    response = client.get("/history")

    assert response.status_code == 200
    assert response.json() == []