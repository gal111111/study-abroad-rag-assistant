import re
from collections import Counter
from collections.abc import Iterator

from opencc import OpenCC
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.chunking import TextChunk
from app.schemas import SourceChunk

HAN_RUN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")


def han_bigrams(text: str) -> list[str]:
    """Keep adjacent Han characters together without assuming spaces between words."""
    return [
        run[index : index + 2]
        for run in HAN_RUN.findall(text)
        for index in range(len(run) - 1)
    ]


def _han_index_documents(documents: list[str]) -> Iterator[str]:
    """Index both scripts once so even offline clients can query the original sources."""
    simplified = OpenCC("hk2s.json")
    traditional = OpenCC("s2hk.json")
    for document in documents:
        if not HAN_RUN.search(document):
            yield ""
            continue
        # Counter union keeps the largest count for each bigram. Shared spellings
        # like 香港 retain their true frequency instead of gaining two extra votes.
        counts = Counter(han_bigrams(document))
        counts |= Counter(han_bigrams(simplified.convert(document)))
        counts |= Counter(han_bigrams(traditional.convert(document)))
        # Spaces keep the analyzer from inventing bigrams across token boundaries.
        yield " ".join(counts.elements())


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
        documents = [f"{chunk.title}\n{chunk.content}" for chunk in chunks]
        self._matrix = self._vectorizer.fit_transform(documents)
        self._han_vectorizer = None
        self._han_matrix = None
        if any(han_bigrams(doc) for doc in documents):
            self._han_vectorizer = TfidfVectorizer(analyzer=han_bigrams)
            self._han_matrix = self._han_vectorizer.fit_transform(_han_index_documents(documents))

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def search(self, query: str, *, top_k: int = 4) -> list[SourceChunk]:
        if top_k < 1:
            raise ValueError("top_k must be positive")
        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self._matrix).ravel()
        if self._han_vectorizer is not None and self._han_matrix is not None:
            han_query = self._han_vectorizer.transform([query])
            han_scores = cosine_similarity(han_query, self._han_matrix).ravel()
            if han_query.nnz:
                scores = 0.25 * scores + 0.75 * han_scores if query_vector.nnz else han_scores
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
