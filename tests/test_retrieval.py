import pytest

from app.chunking import TextChunk
from app.config import DEMO_DIR, Settings
from app.rag import RAGService
from app.retrieval import TfidfRetriever, _han_index_documents


def test_retriever_returns_relevant_chunk_first() -> None:
    chunks = [
        TextChunk("1", "UK Documents", "test", "passport transcript IELTS recommendation"),
        TextChunk("2", "Visa", "test", "arrival housing transport"),
    ]
    retriever = TfidfRetriever(chunks)

    results = retriever.search("What transcript documents are needed?", top_k=2)

    assert [result.title for result in results] == ["UK Documents"]
    assert results[0].score > 0


def test_traditional_query_returns_original_simplified_passage() -> None:
    chunk = TextChunk("1", "入学申请", "清单.md", "请提交成绩单与个人陈述。")
    retriever = TfidfRetriever([chunk])
    (result,) = retriever.search("成績單")
    assert (result.id, result.title, result.source, result.content) == (
        chunk.id,
        chunk.title,
        chunk.source,
        chunk.content,
    )
    assert retriever.search("成單") == []


def test_shared_bigrams_are_counted_once_per_occurrence() -> None:
    (indexed,) = _han_index_documents(["香港 香港 學費"])
    assert sorted(indexed.split()) == sorted(["香港", "香港", "學費", "学费"])


@pytest.fixture(scope="module")
def demo_service() -> RAGService:
    return RAGService(Settings(_env_file=None, knowledge_base_path=DEMO_DIR / "knowledge_base.md"))


@pytest.mark.parametrize(
    ("simplified", "traditional", "expected_title"),
    [
        ("成绩单", "成績單", "香港碩士申請文件"),
        ("奖学金", "獎學金", "留學預算與學校比較"),
        ("个人陈述", "個人陳述", "香港碩士申請文件"),
        ("学费和奖学金", "學費和獎學金", "留學預算與學校比較"),
        ("学历证明", "學歷證明", "香港碩士申請文件"),
    ],
)
def test_same_top_source_across_scripts(
    demo_service: RAGService, simplified: str, traditional: str, expected_title: str
) -> None:
    (source,) = demo_service.search(simplified, top_k=1)
    (original,) = demo_service.search(traditional, top_k=1)
    assert source.title == expected_title
    assert source.id == original.id
    assert source.content == original.content
    assert simplified not in source.content
