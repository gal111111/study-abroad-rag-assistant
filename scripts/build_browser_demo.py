"""Export the bundled Python retriever as a self-contained, offline HTML demo."""

import argparse
import json
from pathlib import Path

from app.config import DEMO_DIR, Settings
from app.rag import RAGService

ROOT = Path(__file__).resolve().parents[1]


def export_vectorizer(vectorizer, matrix):
    if vectorizer is None or matrix is None:
        return None
    return {
        "vocabulary": vectorizer.vocabulary_,
        "idf": vectorizer.idf_.tolist(),
        "vectors": [
            dict(zip(map(int, row.indices), row.data.tolist(), strict=True)) for row in matrix
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "index.html")
    parser.add_argument("--knowledge-base", type=Path, default=DEMO_DIR / "knowledge_base.md")
    parser.add_argument(
        "--include-pdfs", action="store_true", help="Also index top-level PDFs in a directory"
    )
    args = parser.parse_args()
    output = args.output
    # The Pages workflow uses the bundled sample, irrespective of environment settings.
    retriever = RAGService(
        Settings(_env_file=None, knowledge_base_path=args.knowledge_base,
                 include_pdfs=args.include_pdfs, chunk_size=850, chunk_overlap=140)
    ).retriever
    payload = {
        "sources": [vars(chunk) for chunk in retriever._chunks],
        "words": export_vectorizer(retriever._vectorizer, retriever._matrix),
        "han": export_vectorizer(retriever._han_vectorizer, retriever._han_matrix),
        "stopWords": sorted(retriever._vectorizer.get_stop_words()),
    }
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (ROOT / "demo" / "index.html").read_text(encoding="utf-8")
    script = (ROOT / "demo" / "search.js").read_text(encoding="utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace("/* DEMO_SCRIPT */", script)
                      .replace("/* DEMO_INDEX */", data), encoding="utf-8")
    print(f"Wrote {output} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
