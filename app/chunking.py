from dataclasses import dataclass
from hashlib import sha1


@dataclass(frozen=True)
class TextChunk:
    id: str
    title: str
    source: str
    content: str


def split_markdown_sections(text: str, source: str) -> list[tuple[str, str]]:
    """Split markdown into titled sections while keeping content readable."""

    sections: list[tuple[str, list[str]]] = []
    current_title = "Overview"
    current_lines: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("#"):
            if current_lines:
                sections.append((current_title, current_lines))
            current_title = line.lstrip("#").strip() or source
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_title, current_lines))

    parsed_sections = []
    for title, lines in sections:
        content = "\n".join(lines).strip()
        if content:
            parsed_sections.append((title, content))
    return parsed_sections


def chunk_text(
    text: str,
    *,
    source: str,
    chunk_size: int = 850,
    overlap: int = 140,
    plain_title: str | None = None,
) -> list[TextChunk]:
    """Create overlapping chunks from markdown-like text."""

    if overlap < 0:
        raise ValueError("overlap must be non-negative")
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be larger than overlap")

    chunks: list[TextChunk] = []
    sections = (
        [(plain_title, text)] if plain_title is not None else split_markdown_sections(text, source)
    )
    for title, section in sections:
        normalized = " ".join(section.split())
        if len(normalized) <= chunk_size:
            chunks.append(_make_chunk(title, source, normalized))
            continue

        start = 0
        while start < len(normalized):
            end = min(start + chunk_size, len(normalized))
            window = normalized[start:end]
            if end < len(normalized):
                last_period = max(window.rfind(". "), window.rfind("; "), window.rfind("。"))
                # Only shorten a window if the next one can still advance.
                if last_period > chunk_size * 0.55 and last_period + 1 > overlap:
                    end = start + last_period + 1
                    window = normalized[start:end]
            chunks.append(_make_chunk(title, source, window.strip()))
            if end >= len(normalized):
                break
            start = end - overlap

    return chunks


def _make_chunk(title: str, source: str, content: str) -> TextChunk:
    digest = sha1(f"{source}:{title}:{content}".encode()).hexdigest()[:12]
    return TextChunk(id=digest, title=title, source=source, content=content)
