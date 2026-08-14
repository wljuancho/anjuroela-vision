"""Integration: POST /analyze through the real FastAPI application."""

from __future__ import annotations

import pytest
from starlette.testclient import TestClient

pytestmark = pytest.mark.integration


@pytest.fixture
def client() -> TestClient:
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_analyze_endpoint_returns_completed_session(client) -> None:
    response = client.post(
        "/analyze",
        json={"video_url": "https://example.test/video.mp4"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["video_url"] == "https://example.test/video.mp4"
    assert body["pipeline"] == "analyze"
    assert body["session_id"]
    assert body["correlation_id"] == body["session_id"]
    assert body["total_detections"] == 0
    assert isinstance(body["duration_ms"], (int, float))


def test_analyze_endpoint_accepts_config_and_request_id(client) -> None:
    response = client.post(
        "/analyze",
        json={
            "video_url": "https://example.test/video.mp4",
            "config": {"confidence_threshold": 0.9},
            "request_id": "req-123",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_analyze_endpoint_rejects_missing_video_url(client) -> None:
    response = client.post("/analyze", json={})

    assert response.status_code == 422
