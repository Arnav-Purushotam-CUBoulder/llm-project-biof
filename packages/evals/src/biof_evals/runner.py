from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from biof_evals.benchmark import GOLDEN_RETRIEVAL_CASES, retrieval_recall


@dataclass(slots=True)
class EvalResult:
    case: str
    retrieval_recall: float


def run_retrieval_eval(resolver: Callable[[str], list[str]]) -> list[EvalResult]:
    results: list[EvalResult] = []
    for case in GOLDEN_RETRIEVAL_CASES:
        retrieved_titles = resolver(case.question)
        results.append(
            EvalResult(
                case=case.question,
                retrieval_recall=retrieval_recall(
                    expected_titles=case.expected_source_titles,
                    retrieved_titles=retrieved_titles,
                ),
            )
        )
    return results
