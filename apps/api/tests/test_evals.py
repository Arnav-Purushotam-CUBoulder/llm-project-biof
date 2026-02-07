from pathlib import Path

from biof_api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
HEADERS = {"Authorization": "Bearer dev-token"}


def test_benchmark_endpoint_returns_grade_and_case_results() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()

    first = client.post(
        "/api/v1/sources/ingest/file",
        headers=HEADERS,
        json={"path": str(source_path), "title": "Mock Biomedical Study"},
    )
    second = client.post(
        "/api/v1/sources/ingest/file",
        headers=HEADERS,
        json={"path": str(source_path), "title": "Mock CRISPR Review 2025"},
    )
    assert first.status_code == 200
    assert second.status_code == 200

    benchmark = client.post(
        "/api/v1/evals/benchmark",
        headers=HEADERS,
        json={"pass_threshold": 0.4, "recent_query_window": 25},
    )
    assert benchmark.status_code == 200

    payload = benchmark.json()
    assert payload["benchmark_grade"] in {"A", "B", "C", "D"}
    assert len(payload["case_results"]) >= 1
    assert 0.0 <= payload["overall_recall"] <= 1.0
