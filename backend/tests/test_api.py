"""
ImmuCore API Tests
------------------
Tests for the FastAPI application endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture
def client():
    return TestClient(app)


# --- Test 1: Health check returns 200 ---
def test_health_check_status(client):
    response = client.get("/health")
    assert response.status_code == 200


# --- Test 2: Health check body contains correct keys ---
def test_health_check_body(client):
    response = client.get("/health")
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app"] == "ImmuCore"
    assert "database" in data


# --- Test 3: Root endpoint returns 200 ---
def test_root_status(client):
    response = client.get("/")
    assert response.status_code == 200


# --- Test 4: Root endpoint returns welcome message ---
def test_root_message(client):
    response = client.get("/")
    data = response.json()
    assert "ImmuCore" in data["message"]


# --- Test 5: 404 on unknown route ---
def test_unknown_route_404(client):
    response = client.get("/nonexistent")
    assert response.status_code == 404
