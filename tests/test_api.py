from backend.api import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_health():
    response = client.get("/test")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
