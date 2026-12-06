from functools import lru_cache
from importlib.metadata import version
from typing import Annotated

from fastapi import FastAPI, Query

from app.config import get_settings
from app.rag import RAGService
from app.schemas import AskRequest, AskResponse, HealthResponse, SearchResponse

app = FastAPI(
    title="Study Abroad RAG Assistant",
    description="Source-grounded RAG API for study-abroad consulting workflows.",
    version=version("study-abroad-rag-assistant"),
)


@lru_cache
def get_rag_service() -> RAGService:
    return RAGService(get_settings())


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    service = get_rag_service()
    settings = get_settings()
    return HealthResponse(
        status="ok",
        chunks=service.chunk_count,
        llm_configured=bool(settings.openai_api_key),
    )


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    service = get_rag_service()
    return await service.ask(request.question, top_k=request.top_k, use_llm=request.use_llm)


@app.get("/search", response_model=SearchResponse)
def search(
    query: Annotated[str, Query(min_length=3)],
    top_k: Annotated[int, Query(ge=1, le=8)] = 4,
) -> SearchResponse:
    service = get_rag_service()
    return SearchResponse(query=query, results=service.search(query, top_k=top_k))
