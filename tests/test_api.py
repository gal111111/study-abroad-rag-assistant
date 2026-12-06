from fastapi.testclient import TestClient

from app import rag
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


def test_out_of_corpus_question_has_no_sources_or_provider_call(monkeypatch) -> None:
    async def unexpected_provider_call(*args, **kwargs):
        raise AssertionError("Unsupported questions must not be sent to the provider")

    monkeypatch.setattr(rag, "generate_with_openai", unexpected_provider_call)
    client = TestClient(app)
    question = "zirconium quasicrystals zeptosecond"
    response = client.post("/ask", json={"question": question})

    assert response.status_code == 200
    assert response.json()["sources"] == []
    assert response.json()["used_llm"] is False
    assert "could not find relevant" in response.json()["answer"]
    assert client.get("/search", params={"query": question, "top_k": -1}).status_code == 422
