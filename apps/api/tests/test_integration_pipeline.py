from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)
HEADERS = {"Authorization": "Bearer dev-token"}


def test_end_to_end_pipeline() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()

    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers=HEADERS,
        json={
            "path": str(source_path),
            "title": "E2E Study",
            "metadata": {"topic": "glioblastoma", "year": 2025},
        },
    )
    assert ingest.status_code == 200

    retrieval = client.post(
        "/api/v1/retrieval/query",
        headers=HEADERS,
        json={"query": "interferon pathway glioblastoma", "top_k": 3},
    )
    assert retrieval.status_code == 200
    assert len(retrieval.json()["results"]) >= 1

    graph = client.post(
        "/api/v1/graph/query",
        headers=HEADERS,
        json={"query": "interferon", "top_k": 3},
    )
    assert graph.status_code == 200
    assert len(graph.json()["hits"]) >= 1

    chat = client.post(
        "/api/v1/chat/query",
        headers=HEADERS,
        json={"question": "compare evidence and relationships for interferon in glioblastoma"},
    )
    assert chat.status_code == 200
    assert chat.json()["route"] == "blended"
