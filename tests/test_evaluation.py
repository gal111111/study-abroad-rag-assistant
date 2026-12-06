from pathlib import Path

from app.config import Settings
from app.evaluation import evaluate_retrieval, load_evaluation_cases, summarize_results
from app.rag import RAGService


def test_retrieval_evaluation_hits_expected_sources() -> None:
    service = RAGService(Settings())
    cases = load_evaluation_cases(Path("app/demo/retrieval_cases.json"))

    results = evaluate_retrieval(service, cases, top_k=4)
    summary = summarize_results(results)

    assert summary["cases"] == len(cases)
    assert summary["hit_rate"] >= 0.8
    assert all(result.top_source for result in results if result.expected_source is not None)
    assert all(result.hit for result in results if result.expected_source is None)
