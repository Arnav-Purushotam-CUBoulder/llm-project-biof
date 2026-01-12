from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_retrieval_query_returns_ranked_chunks() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()

    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers={"Authorization": "Bearer dev-token"},
        json={"path": str(source_path), "title": "Retrieval Study", "metadata": {"topic": "immunology"}},
    )
    assert ingest.status_code == 200

    response = client.post(
        "/api/v1/retrieval/query",
        headers={"Authorization": "Bearer dev-token"},
        json={"query": "immune signaling in glioblastoma", "top_k": 4},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["query"] == "immune signaling in glioblastoma"
    assert len(payload["results"]) >= 1
    assert "score" in payload["results"][0]
