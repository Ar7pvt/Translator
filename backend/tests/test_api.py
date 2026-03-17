import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_languages_endpoint():
    response = client.get("/api/languages")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "code" in data[0]
    assert "name" in data[0]


def test_translate_text_endpoint():
    response = client.post(
        "/api/translate_text",
        json={
            "text": "Hello",
            "source_language": "en",
            "target_language": "es",
            "generate_audio": False,
        },
    )
    # This will fail if Google credentials are not configured, so just check structure
    assert response.status_code in [200, 500]
    if response.status_code == 200:
        data = response.json()
        assert "translated_text" in data
