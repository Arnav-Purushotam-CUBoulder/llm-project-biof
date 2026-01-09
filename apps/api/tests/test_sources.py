from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_ingest_file_and_list_sources() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()

    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers={"Authorization": "Bearer dev-token"},
        json={
            "path": str(source_path),
            "title": "Mock Biomedical Study",
            "metadata": {"topic": "oncology", "year": 2025},
        },
    )
    assert ingest.status_code == 200
    body = ingest.json()
    assert body["title"] == "Mock Biomedical Study"
    assert body["chunk_count"] >= 1

    listed = client.get("/api/v1/sources", headers={"Authorization": "Bearer dev-token"})
    assert listed.status_code == 200
    assert len(listed.json()["items"]) >= 1
