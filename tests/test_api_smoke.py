from fastapi.testclient import TestClient
from backend.service import create_backend_app

client = TestClient(create_backend_app())


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["database"] is True


def test_transactions_and_analytics_routes():
    user_id = 1
    tx_resp = client.get(f"/transactions/{user_id}")
    assert tx_resp.status_code == 200
    assert "transactions" in tx_resp.json()

    analytics_resp = client.get(f"/analytics/{user_id}")
    assert analytics_resp.status_code == 200
    assert "burn_rate" in analytics_resp.json()
