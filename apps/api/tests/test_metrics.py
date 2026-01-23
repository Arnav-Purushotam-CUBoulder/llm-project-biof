from fastapi.testclient import TestClient

from biof_api.main import app


client = TestClient(app)


def test_metrics_endpoint_exposes_prometheus_metrics() -> None:
    client.get("/api/v1/health")
    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    assert "biof_http_requests_total" in response.text
