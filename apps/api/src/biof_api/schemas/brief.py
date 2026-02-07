from datetime import datetime, timezone

from pydantic import BaseModel, Field


class BriefGenerateRequest(BaseModel):
    question: str
    top_k: int = Field(default=6, ge=1, le=20)
    include_graph: bool = True


class BriefEvidenceRow(BaseModel):
    claim: str
    source_title: str
    source_uri: str
    snippet: str
    score: float


class ResearchBriefResponse(BaseModel):
    question: str
    executive_summary: str
    key_findings: list[str]
    graph_insights: list[str]
    evidence_rows: list[BriefEvidenceRow]
    confidence: float
    estimated_minutes_saved: int
    markdown: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
