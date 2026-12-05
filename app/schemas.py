from pydantic import BaseModel, Field


class SourceChunk(BaseModel):
    id: str
    title: str
    source: str
    content: str
    score: float = Field(ge=0.0)


class AskRequest(BaseModel):
    question: str = Field(
        min_length=3,
        examples=["What documents are required for UK applications?"],
    )
    top_k: int = Field(default=4, ge=1, le=8)
    use_llm: bool = True


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    used_llm: bool


class SearchResponse(BaseModel):
    query: str
    results: list[SourceChunk]


class HealthResponse(BaseModel):
    status: str
    chunks: int
    llm_configured: bool


class EvaluationCase(BaseModel):
    id: str
    question: str
    expected_source: str | None
    expected_terms: list[str] = Field(default_factory=list)


class EvaluationResult(BaseModel):
    id: str
    question: str
    expected_source: str | None
    top_source: str | None
    hit: bool
    matched_terms: list[str]
    score: float
