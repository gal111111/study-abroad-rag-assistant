import json
from pathlib import Path

from pydantic import TypeAdapter

from app.rag import RAGService
from app.schemas import EvaluationCase, EvaluationResult


def load_evaluation_cases(path: Path) -> list[EvaluationCase]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return TypeAdapter(list[EvaluationCase]).validate_python(data)


def evaluate_retrieval(
    service: RAGService,
    cases: list[EvaluationCase],
    *,
    top_k: int = 4,
) -> list[EvaluationResult]:
    results: list[EvaluationResult] = []
    for case in cases:
        sources = service.search(case.question, top_k=top_k)
        top_source = sources[0].title if sources else None
        combined_text = " ".join(source.content.lower() for source in sources)
        matched_terms = [term for term in case.expected_terms if term.lower() in combined_text]
        hit = (
            not sources if case.expected_source is None
            else any(source.title == case.expected_source for source in sources)
        )
        results.append(
            EvaluationResult(
                id=case.id,
                question=case.question,
                expected_source=case.expected_source,
                top_source=top_source,
                hit=hit,
                matched_terms=matched_terms,
                score=1.0 if hit else 0.0,
            )
        )
    return results


def summarize_results(results: list[EvaluationResult]) -> dict[str, float | int]:
    total = len(results)
    hits = sum(1 for result in results if result.hit)
    term_matches = sum(len(result.matched_terms) for result in results)
    hit_rate = hits / total if total else 0.0
    average_matched_terms = term_matches / total if total else 0.0
    return {
        "cases": total,
        "hits": hits,
        "hit_rate": round(hit_rate, 3),
        "matched_terms": term_matches,
        "average_matched_terms": round(average_matched_terms, 3),
    }
