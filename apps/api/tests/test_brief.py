from pathlib import Path

from biof_api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
HEADERS = {"Authorization": "Bearer dev-token"}


def test_generate_research_brief_returns_markdown_and_findings() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()

    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers=HEADERS,
        json={"path": str(source_path), "title": "Brief Study", "metadata": {"topic": "oncology"}},
    )
    assert ingest.status_code == 200

    response = client.post(
        "/api/v1/brief/generate",
        headers=HEADERS,
        json={"question": "Summarize evidence around interferon signaling in glioblastoma."},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["confidence"] > 0.2
    assert len(payload["key_findings"]) >= 1
    assert "# Research Brief" in payload["markdown"]
    assert payload["estimated_minutes_saved"] >= 12
