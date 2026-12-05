import argparse
import asyncio
from pathlib import Path

from app.config import DEMO_DIR, get_settings
from app.evaluation import evaluate_retrieval, load_evaluation_cases, summarize_results
from app.rag import RAGService


def main() -> None:
    parser = argparse.ArgumentParser(description="Study Abroad RAG Assistant CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ask_parser = subparsers.add_parser("ask", help="Ask a question")
    ask_parser.add_argument("question")
    ask_parser.add_argument("--top-k", type=int, default=4)
    ask_parser.add_argument("--no-llm", action="store_true", help="Disable optional LLM call")

    search_parser = subparsers.add_parser("search", help="Search retrieved chunks")
    search_parser.add_argument("query")
    search_parser.add_argument("--top-k", type=int, default=4)

    batch_parser = subparsers.add_parser("batch", help="Answer questions from a text file")
    batch_parser.add_argument("questions_file", type=Path)
    batch_parser.add_argument("--top-k", type=int, default=4)
    batch_parser.add_argument("--no-llm", action="store_true", help="Disable optional LLM call")

    eval_parser = subparsers.add_parser("eval", help="Run retrieval evaluation cases")
    eval_parser.add_argument("--cases", type=Path, default=DEMO_DIR / "retrieval_cases.json")
    eval_parser.add_argument("--top-k", type=int, default=4)
    eval_parser.add_argument(
        "--require-all", action="store_true", help="Exit with an error if a source is missed"
    )

    args = parser.parse_args()
    if args.top_k < 1:
        parser.error("--top-k must be positive")
    service = RAGService(get_settings())

    if args.command == "ask":
        response = asyncio.run(
            service.ask(args.question, top_k=args.top_k, use_llm=not args.no_llm)
        )
        print(response.answer)
        print("\nSources:")
        for idx, source in enumerate(response.sources, start=1):
            print(f"[{idx}] {source.title} ({source.source}) score={source.score:.3f}")
    elif args.command == "search":
        for idx, source in enumerate(service.search(args.query, top_k=args.top_k), start=1):
            print(f"[{idx}] {source.title} ({source.source}) score={source.score:.3f}")
            print(source.content[:300].strip())
            print()
    elif args.command == "batch":
        questions = [
            line.strip()
            for line in args.questions_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        for number, question in enumerate(questions, start=1):
            response = asyncio.run(
                service.ask(question, top_k=args.top_k, use_llm=not args.no_llm)
            )
            print(f"\n## {number}. {question}\n")
            print(response.answer)
    elif args.command == "eval":
        cases = load_evaluation_cases(args.cases)
        results = evaluate_retrieval(service, cases, top_k=args.top_k)
        summary = summarize_results(results)
        print("Retrieval evaluation")
        print(f"Cases: {summary['cases']}")
        print(f"Hits: {summary['hits']}")
        print(f"Hit rate: {summary['hit_rate']:.3f}")
        print(f"Average matched terms: {summary['average_matched_terms']:.3f}")
        print()
        for result in results:
            status = "PASS" if result.hit else "FAIL"
            print(
                f"{status} {result.id}: "
                f"top={result.top_source!r}, expected={result.expected_source!r}"
            )


        if args.require_all and (not results or any(not result.hit for result in results)):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
