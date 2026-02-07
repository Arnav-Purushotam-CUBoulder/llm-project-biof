from __future__ import annotations

from statistics import fmean

from biof_api.db.models import QueryLog
from biof_api.schemas.evals import (
    BenchmarkCaseResult,
    BenchmarkRunRequest,
    BenchmarkSummaryResponse,
)
from biof_api.schemas.retrieval import RetrievalQueryRequest
from biof_api.services.retrieval import RetrievalService
from biof_evals.benchmark import GOLDEN_RETRIEVAL_CASES
from biof_evals.runner import run_retrieval_eval
from biof_evals.scorers import citation_density, heuristic_faithfulness
from sqlalchemy.orm import Session


class EvalService:
    def __init__(self, db: Session):
        self.db = db
        self.retrieval = RetrievalService(db)

    def _resolver(self, question: str) -> list[str]:
        response = self.retrieval.query(RetrievalQueryRequest(query=question, top_k=8))
        ordered_titles: list[str] = []
        seen: set[str] = set()

        for row in response.results:
            if row.title not in seen:
                ordered_titles.append(row.title)
                seen.add(row.title)

        return ordered_titles

    @staticmethod
    def _grade_from_scores(overall_recall: float, avg_faithfulness: float) -> str:
        combined = (overall_recall + avg_faithfulness) / 2.0
        if combined >= 0.85:
            return "A"
        if combined >= 0.7:
            return "B"
        if combined >= 0.55:
            return "C"
        return "D"

    def benchmark(self, payload: BenchmarkRunRequest) -> BenchmarkSummaryResponse:
        retrieval_results = run_retrieval_eval(self._resolver)

        case_results: list[BenchmarkCaseResult] = []
        for case, result in zip(
            GOLDEN_RETRIEVAL_CASES,
            retrieval_results,
            strict=False,
        ):
            case_results.append(
                BenchmarkCaseResult(
                    question=case.question,
                    expected_titles=case.expected_source_titles,
                    retrieved_titles=self._resolver(case.question),
                    recall=result.retrieval_recall,
                )
            )

        overall_recall = fmean(result.recall for result in case_results) if case_results else 0.0
        pass_rate = (
            sum(1 for row in case_results if row.recall >= payload.pass_threshold)
            / len(case_results)
            if case_results
            else 0.0
        )

        logs = (
            self.db.query(QueryLog)
            .order_by(QueryLog.created_at.desc())
            .limit(payload.recent_query_window)
            .all()
        )

        faithfulness_scores: list[float] = []
        citation_scores: list[float] = []
        latencies: list[float] = []

        for log in logs:
            citations = log.citations_json or []
            snippets = [str(citation.get("snippet", "")) for citation in citations]
            faithfulness_scores.append(heuristic_faithfulness(log.answer, snippets))
            citation_scores.append(citation_density(log.answer, len(citations)))
            latencies.append(float(log.latency_ms))

        avg_faithfulness = fmean(faithfulness_scores) if faithfulness_scores else 0.0
        avg_citation_density = fmean(citation_scores) if citation_scores else 0.0
        avg_latency_ms = fmean(latencies) if latencies else 0.0

        return BenchmarkSummaryResponse(
            overall_recall=round(overall_recall, 3),
            pass_rate=round(pass_rate, 3),
            avg_faithfulness=round(avg_faithfulness, 3),
            avg_citation_density=round(avg_citation_density, 3),
            avg_latency_ms=round(avg_latency_ms, 1),
            benchmark_grade=self._grade_from_scores(overall_recall, avg_faithfulness),
            case_results=case_results,
        )
