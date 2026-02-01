from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RetrievalCase:
    question: str
    expected_source_titles: list[str]


GOLDEN_RETRIEVAL_CASES: list[RetrievalCase] = [
    RetrievalCase(
        question="Which pathways influence temozolomide resistance?",
        expected_source_titles=["Mock CRISPR Review 2025", "Mock Biomedical Study"],
    ),
    RetrievalCase(
        question="What does the evidence say about interferon signaling?",
        expected_source_titles=["Mock Biomedical Study"],
    ),
]


def retrieval_recall(expected_titles: list[str], retrieved_titles: list[str]) -> float:
    expected = {title.lower() for title in expected_titles}
    retrieved = {title.lower() for title in retrieved_titles}
    if not expected:
        return 1.0
    return len(expected.intersection(retrieved)) / len(expected)
