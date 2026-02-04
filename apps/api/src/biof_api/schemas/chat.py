from enum import StrEnum

from pydantic import BaseModel, Field


class AgentRoute(StrEnum):
    AUTO = "auto"
    RETRIEVAL = "retrieval"
    GRAPH = "graph"
    ANALYTICS = "analytics"
    BLENDED = "blended"


class ChatQueryRequest(BaseModel):
    question: str
    session_id: str | None = None
    mode: AgentRoute = AgentRoute.AUTO
    top_k: int = Field(default=6, ge=1, le=20)


class ChatCitation(BaseModel):
    title: str
    source_uri: str
    snippet: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    route: AgentRoute
    confidence: float
    citations: list[ChatCitation]
    latency_ms: int


class SessionSummary(BaseModel):
    id: str
    title: str
    query_count: int


class SessionListResponse(BaseModel):
    items: list[SessionSummary]
