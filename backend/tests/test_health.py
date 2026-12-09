from .conftest import API


def test_health_ok(client):
    resp = client.get(f"{API}/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "app": "Aikido App"}
