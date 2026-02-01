from biof_evals.benchmark import retrieval_recall
from biof_evals.scorers import citation_density, heuristic_faithfulness


def test_retrieval_recall() -> None:
    value = retrieval_recall(["A", "B"], ["B", "C"])
    assert value == 0.5


def test_citation_density_bounds() -> None:
    value = citation_density("a short answer for testing", citation_count=3)
    assert 0.0 <= value <= 1.0


def test_faithfulness_scores_overlap() -> None:
    answer = "Interferon signaling correlates with treatment response in glioblastoma"
    snippets = ["Interferon signaling pathways correlate with treatment response"]

    score = heuristic_faithfulness(answer, snippets)
    assert score > 0.3
