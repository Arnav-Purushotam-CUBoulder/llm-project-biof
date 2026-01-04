from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_auth_requires_token() -> None:
    response = client.get("/api/v1/auth/validate")
    assert response.status_code == 401


def test_auth_accepts_valid_token() -> None:
    response = client.get("/api/v1/auth/validate", headers={"Authorization": "Bearer dev-token"})
    assert response.status_code == 200
    assert response.json()["valid"] is True
