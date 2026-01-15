from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_graph_query_returns_hits() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()
    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers={"Authorization": "Bearer dev-token"},
        json={"path": str(source_path), "title": "Graph Study", "metadata": {"topic": "oncology"}},
    )
    assert ingest.status_code == 200

    response = client.post(
        "/api/v1/graph/query",
        headers={"Authorization": "Bearer dev-token"},
        json={"query": "glioblastoma", "top_k": 5},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["query"] == "glioblastoma"
    assert len(payload["hits"]) >= 1
