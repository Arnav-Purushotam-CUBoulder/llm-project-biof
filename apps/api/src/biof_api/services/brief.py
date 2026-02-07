from __future__ import annotations

from statistics import fmean

from biof_api.schemas.brief import (
    BriefEvidenceRow,
    BriefGenerateRequest,
    ResearchBriefResponse,
)
from biof_api.schemas.graph import GraphQueryRequest
from biof_api.schemas.retrieval import RetrievalQueryRequest
from biof_api.services.graph import GraphService
from biof_api.services.retrieval import RetrievalService
from sqlalchemy.orm import Session


def _claim_from_snippet(snippet: str) -> str:
    sentence = snippet.split(".")[0].strip()
    if not sentence:
        sentence = snippet[:120].strip()
    if not sentence.endswith("."):
        sentence = f"{sentence}."
    return sentence


def _render_markdown(
    question: str,
    executive_summary: str,
    findings: list[str],
    graph_insights: list[str],
    evidence_rows: list[BriefEvidenceRow],
    confidence: float,
    minutes_saved: int,
) -> str:
    lines = [
        "# Research Brief",
        "",
        f"**Question:** {question}",
        f"**Confidence:** {confidence:.2f}",
        f"**Estimated Time Saved:** ~{minutes_saved} minutes",
        "",
        "## Executive Summary",
        executive_summary,
        "",
        "## Key Findings",
    ]

    for finding in findings:
        lines.append(f"- {finding}")

    if graph_insights:
        lines.extend(["", "## Graph Signals"])
        for insight in graph_insights:
            lines.append(f"- {insight}")

    lines.extend(["", "## Evidence Table", "| Claim | Source | Score |", "| --- | --- | --- |"])
    for row in evidence_rows:
        lines.append(
            f"| {row.claim} | [{row.source_title}]({row.source_uri}) | {row.score:.2f} |"
        )

    return "\n".join(lines)


class ResearchBriefService:
    def __init__(self, db: Session):
        self.retrieval = RetrievalService(db)
        self.graph = GraphService()

    def generate(self, payload: BriefGenerateRequest) -> ResearchBriefResponse:
        retrieval = self.retrieval.query(
            RetrievalQueryRequest(query=payload.question, top_k=payload.top_k)
        )
        graph_hits = []
        if payload.include_graph:
            graph_hits = self.graph.query(
                GraphQueryRequest(query=payload.question, top_k=min(payload.top_k, 6))
            ).hits

        evidence_rows = [
            BriefEvidenceRow(
                claim=_claim_from_snippet(result.text),
                source_title=result.title,
                source_uri=result.source_uri,
                snippet=result.text[:260],
                score=result.score,
            )
            for result in retrieval.results
        ]

        key_findings = list(dict.fromkeys(row.claim for row in evidence_rows[:5]))
        graph_insights = list(
            dict.fromkeys(
                f"{hit.target} appears as `{hit.relation}` evidence in {hit.title}."
                for hit in graph_hits
            )
        )

        if evidence_rows:
            executive_summary = (
                "Retrieved evidence converges on consistent findings across indexed studies. "
                f"Top signal: {evidence_rows[0].claim}"
            )
            confidence = min(0.99, round(fmean(row.score for row in evidence_rows) + 0.22, 2))
        else:
            executive_summary = "No strong evidence was retrieved for this question in the current workspace."
            confidence = 0.25

        minutes_saved = min(45, max(12, len(evidence_rows) * 6 + len(graph_insights) * 3))
        markdown = _render_markdown(
            question=payload.question,
            executive_summary=executive_summary,
            findings=key_findings,
            graph_insights=graph_insights,
            evidence_rows=evidence_rows,
            confidence=confidence,
            minutes_saved=minutes_saved,
        )

        return ResearchBriefResponse(
            question=payload.question,
            executive_summary=executive_summary,
            key_findings=key_findings,
            graph_insights=graph_insights,
            evidence_rows=evidence_rows,
            confidence=confidence,
            estimated_minutes_saved=minutes_saved,
            markdown=markdown,
        )
