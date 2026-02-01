from biof_evals.runner import run_retrieval_eval


def test_run_retrieval_eval() -> None:
    def resolver(_question: str) -> list[str]:
        return ["Mock Biomedical Study"]

    results = run_retrieval_eval(resolver)
    assert len(results) >= 1
    assert all(0.0 <= result.retrieval_recall <= 1.0 for result in results)
