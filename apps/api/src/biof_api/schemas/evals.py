from datetime import datetime, timezone

from pydantic import BaseModel, Field


class BenchmarkRunRequest(BaseModel):
    pass_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    recent_query_window: int = Field(default=50, ge=1, le=500)


class BenchmarkCaseResult(BaseModel):
    question: str
    expected_titles: list[str]
    retrieved_titles: list[str]
    recall: float


class BenchmarkSummaryResponse(BaseModel):
    overall_recall: float
    pass_rate: float
    avg_faithfulness: float
    avg_citation_density: float
    avg_latency_ms: float
    benchmark_grade: str
    case_results: list[BenchmarkCaseResult]
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
