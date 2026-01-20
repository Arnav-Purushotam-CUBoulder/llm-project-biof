from pathlib import Path

from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_chat_stream_emits_token_and_final_events() -> None:
    source_path = Path("data/mock/mock_study.md").resolve()
    ingest = client.post(
        "/api/v1/sources/ingest/file",
        headers={"Authorization": "Bearer dev-token"},
        json={"path": str(source_path), "title": "Stream Study"},
    )
    assert ingest.status_code == 200

    with client.stream(
        "POST",
        "/api/v1/chat/stream",
        headers={"Authorization": "Bearer dev-token"},
        json={"question": "what does this source say about interferon"},
    ) as response:
        assert response.status_code == 200
        text = "".join(response.iter_text())

    assert '"type": "token"' in text
    assert '"type": "final"' in text
