"""Tests for auth."""
from fastapi.testclient import TestClient

from gateway.main import app

client = TestClient(app)


def test_missing_api_key():
    response = client.post("/api/generate", json={"prompt": "test"})
    assert response.status_code == 422
