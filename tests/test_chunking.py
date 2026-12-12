import pytest

from app.chunking import chunk_text, split_markdown_sections


def test_split_markdown_sections_extracts_titles() -> None:
    text = "# A\nhello\n\n## B\nworld"
    sections = split_markdown_sections(text, "demo.md")

    assert sections == [("A", "hello"), ("B", "world")]


def test_chunk_text_creates_stable_ids() -> None:
    text = "# Documents\n" + "passport transcript recommendation letter " * 80
    chunks = chunk_text(text, source="kb.md", chunk_size=120, overlap=20)

    assert len(chunks) > 1
    assert all(chunk.id for chunk in chunks)
    assert all(chunk.title == "Documents" for chunk in chunks)


def test_high_overlap_does_not_advance_to_the_same_sentence() -> None:
    text = "123456。abcdef"
    chunks = chunk_text(text, source="kb.md", chunk_size=10, overlap=8)
    assert [chunk.content for chunk in chunks] == [text[:10], text[2:12], text[4:]]


@pytest.mark.parametrize("overlap", [-1, 10, 11])
def test_invalid_overlap_is_rejected(overlap: int) -> None:
    with pytest.raises(ValueError, match="overlap"):
        chunk_text("123456", source="kb.md", chunk_size=10, overlap=overlap)
