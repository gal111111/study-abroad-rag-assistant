from pathlib import Path

from app.chunking import TextChunk, chunk_text


def load_knowledge_base(path: Path, *, chunk_size: int, overlap: int) -> list[TextChunk]:
    """Load a single markdown file or all markdown files in a directory."""

    if not path.exists():
        raise FileNotFoundError(f"Knowledge base path not found: {path}")

    files = sorted(path.glob("*.md")) if path.is_dir() else [path]
    chunks: list[TextChunk] = []
    for file_path in files:
        text = file_path.read_text(encoding="utf-8")
        chunks.extend(
            chunk_text(
                text,
                source=file_path.name,
                chunk_size=chunk_size,
                overlap=overlap,
            )
        )
    return chunks
