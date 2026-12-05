from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.chunking import TextChunk
from app.schemas import SourceChunk


class TfidfRetriever:
    """Small, transparent retriever suitable for demos and tests."""

    def __init__(self, chunks: list[TextChunk]) -> None:
        if not chunks:
            raise ValueError("At least one chunk is required")
        self._chunks = chunks
        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            stop_words="english",
        )
        self._matrix = self._vectorizer.fit_transform(
            [f"{chunk.title}\n{chunk.content}" for chunk in chunks]
        )

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def search(self, query: str, *, top_k: int = 4) -> list[SourceChunk]:
        if top_k < 1:
            raise ValueError("top_k must be positive")
        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self._matrix).ravel()
        ranked = [idx for idx in (-scores).argsort(kind="stable") if scores[idx] > 0][:top_k]
        results: list[SourceChunk] = []
        for idx in ranked:
            chunk = self._chunks[int(idx)]
            results.append(
                SourceChunk(
                    id=chunk.id,
                    title=chunk.title,
                    source=chunk.source,
                    content=chunk.content,
                    score=float(scores[int(idx)]),
                )
            )
        return results
