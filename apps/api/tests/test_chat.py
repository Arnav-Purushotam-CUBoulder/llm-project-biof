from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_chat_query_returns_answer_and_citations() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()
    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers={"Authorization": "Bearer dev-token"},
        json={"path": str(source_path), "title": "Chat Study", "metadata": {"topic": "oncology"}},
    )
    assert ingest.status_code == 200

    query = client.post(
        "/api/v1/chat/query",
        headers={"Authorization": "Bearer dev-token"},
        json={"question": "compare evidence on interferon pathway in glioblastoma", "mode": "blended"},
    )

    assert query.status_code == 200
    body = query.json()
    assert body["route"] == "blended"
    assert body["confidence"] > 0.5
    assert len(body["citations"]) >= 1


def test_chat_sessions_endpoint_lists_sessions() -> None:
    response = client.get("/api/v1/chat/sessions", headers={"Authorization": "Bearer dev-token"})
    assert response.status_code == 200
    assert "items" in response.json()
