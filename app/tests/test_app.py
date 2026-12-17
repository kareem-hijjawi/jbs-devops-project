import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app  # noqa: E402


@pytest.fixture
def client():
    app.testing = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_index_endpoint_returns_message(client):
    # No Redis available during unit tests -> app should still respond,
    # just report redis as "unavailable" instead of crashing.
    response = client.get("/")
    assert response.status_code == 200
    body = response.get_json()
    assert body["message"] == "Hello from the JBS DevOps demo app!"
    assert "hostname" in body
    assert body["redis"] in ("connected", "unavailable")


def test_metrics_endpoint(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"app_requests_total" in response.data
