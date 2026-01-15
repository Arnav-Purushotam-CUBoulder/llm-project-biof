from pydantic import BaseModel, Field


class GraphQueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=8, ge=1, le=30)


class GraphHitResponse(BaseModel):
    document_id: str
    title: str
    relation: str
    target: str
    score: float


class GraphQueryResponse(BaseModel):
    query: str
    hits: list[GraphHitResponse]
