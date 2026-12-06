from app.chunking import TextChunk
from app.retrieval import TfidfRetriever


def test_retriever_returns_relevant_chunk_first() -> None:
    chunks = [
        TextChunk("1", "UK Documents", "test", "passport transcript IELTS recommendation"),
        TextChunk("2", "Visa", "test", "arrival housing transport"),
    ]
    retriever = TfidfRetriever(chunks)

    results = retriever.search("What transcript documents are needed?", top_k=2)

    assert [result.title for result in results] == ["UK Documents"]
    assert results[0].score > 0
