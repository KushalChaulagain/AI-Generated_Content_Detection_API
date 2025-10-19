"""
Basic API tests
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/api/v1/")
    assert response.status_code == 200
    assert "name" in response.json()
    assert "version" in response.json()


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "models_loaded" in data


def test_models_info():
    """Test models info endpoint"""
    response = client.get("/api/v1/models/info")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "total_models" in data


def test_text_detection():
    """Test text detection endpoint"""
    response = client.post(
        "/api/v1/detect/text",
        json={
            "text": "This is a test text for AI detection analysis.",
            "options": {}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "is_ai_generated" in data
    assert "confidence" in data
    assert "scores" in data
    assert "analysis" in data


def test_text_detection_empty():
    """Test text detection with empty text"""
    response = client.post(
        "/api/v1/detect/text",
        json={
            "text": "",
            "options": {}
        }
    )
    assert response.status_code == 400


def test_text_detection_too_long():
    """Test text detection with text exceeding max length"""
    long_text = "a" * 15000  # Exceeds default 10000 limit
    response = client.post(
        "/api/v1/detect/text",
        json={
            "text": long_text,
            "options": {}
        }
    )
    assert response.status_code == 400

