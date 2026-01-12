from pydantic import BaseModel, Field


class RetrievalQueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=6, ge=1, le=20)


class RetrievalResult(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    text: str
    score: float
    source_uri: str
    metadata: dict


class RetrievalResponse(BaseModel):
    query: str
    results: list[RetrievalResult]
