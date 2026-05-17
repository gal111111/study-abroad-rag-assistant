from fastapi.testclient import TestClient

from app.api import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["chunks"] > 0


def test_ask_endpoint_without_llm() -> None:
    client = TestClient(app)
    response = client.post(
        "/ask",
        json={
            "question": "What documents are required for a UK master application?",
            "use_llm": False,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert "retrieved knowledge base" in payload["answer"]
    assert payload["sources"]
    assert payload["used_llm"] is False
