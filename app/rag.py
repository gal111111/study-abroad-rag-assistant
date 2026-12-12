from app.config import Settings
from app.ingest import load_knowledge_base
from app.llm import generate_fallback_answer, generate_with_openai
from app.retrieval import TfidfRetriever
from app.schemas import AskResponse, SourceChunk


class RAGService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        chunks = load_knowledge_base(
            settings.knowledge_base_path,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
            include_pdfs=settings.include_pdfs,
        )
        self.retriever = TfidfRetriever(chunks)

    @property
    def chunk_count(self) -> int:
        return self.retriever.chunk_count

    def search(self, query: str, *, top_k: int = 4) -> list[SourceChunk]:
        return self.retriever.search(query, top_k=top_k)

    async def ask(self, question: str, *, top_k: int = 4, use_llm: bool = True) -> AskResponse:
        sources = self.search(question, top_k=top_k)
        answer = None
        used_llm = False

        if use_llm and sources:
            answer = await generate_with_openai(question, sources, self.settings)
            used_llm = answer is not None

        if answer is None:
            answer = generate_fallback_answer(question, sources)

        return AskResponse(answer=answer, sources=sources, used_llm=used_llm)
