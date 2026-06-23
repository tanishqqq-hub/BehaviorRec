"""API integration tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app


@pytest.fixture(scope="module")
def client() -> TestClient:
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


class TestHealth:
    def test_health_endpoint(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestRecommendAPI:
    def test_rank_known_user(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/predict/rank",
            json={"user_id": 257597, "top_k": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == 257597
        assert len(data["recommendations"]) <= 5

    def test_user_profile(self, client: TestClient) -> None:
        response = client.get("/api/v1/user/257597/profile")
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == 257597
        assert data["interaction_count"] > 0

    def test_metrics(self, client: TestClient) -> None:
        response = client.get("/api/v1/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "system_health" in data
        assert "evaluation_metrics" in data
