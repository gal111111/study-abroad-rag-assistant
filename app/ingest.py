import logging
from pathlib import Path

from app.chunking import TextChunk, chunk_text

logger = logging.getLogger(__name__)


def _pdf_chunks(path: Path, chunk_size: int, overlap: int) -> list[TextChunk]:
    """Keep page boundaries and count blank pages in one-based citations."""
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    chunks: list[TextChunk] = []
    try:
        with path.open("rb") as stream:
            reader = PdfReader(stream)
            if reader.is_encrypted:
                raise ValueError(f"{path.name}: encrypted PDFs are unsupported")
            for number, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                if not text.strip():
                    continue
                # PDF headings that start with '#' are part of the evidence.
                chunks.extend(
                    chunk_text(
                        text,
                        source=path.name,
                        chunk_size=chunk_size,
                        overlap=overlap,
                        plain_title=f"Page {number}",
                    )
                )
    except PyPdfError as exc:
        raise ValueError(f"{path.name}: could not read this PDF") from exc
    if not chunks:
        logger.warning("%s has no extractable text. Run OCR before indexing it.", path.name)
    return chunks


def load_knowledge_base(
    path: Path, *, chunk_size: int, overlap: int, include_pdfs: bool = False
) -> list[TextChunk]:
    """PDFs require an explicit file path or opt-in for directory ingestion."""
    if not path.exists():
        raise FileNotFoundError(f"Knowledge base path not found: {path}")

    if path.is_dir():
        suffixes = {".md", ".pdf"} if include_pdfs else {".md"}
        files = sorted(
            entry for entry in path.iterdir()
            if entry.suffix.lower() in suffixes and not entry.is_symlink() and entry.is_file()
        )
    else:
        files = [path]
    chunks: list[TextChunk] = []
    for file_path in files:
        if file_path.suffix.lower() == ".pdf":
            chunks.extend(_pdf_chunks(file_path, chunk_size, overlap))
        else:
            chunks.extend(
                chunk_text(
                    file_path.read_text(encoding="utf-8"),
                    source=file_path.name,
                    chunk_size=chunk_size,
                    overlap=overlap,
                )
            )
    if not chunks:
        raise ValueError(
            "No searchable text. Check the corpus, enable PDF directory indexing if needed, "
            "or run OCR on scanned PDFs."
        )
    return chunks
