import pytest
import json
from app import app, interpret_weather_code


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# ── Root & Health ──────────────────────────────

def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200

def test_index_lists_endpoints(client):
    data = json.loads(response := client.get("/")).data
    assert "endpoints" in json.loads(response.data)

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data["status"] == "ok"
    assert "timestamp" in data


# ── /weather endpoint ──────────────────────────

def test_weather_missing_city(client):
    response = client.get("/weather")
    assert response.status_code == 400
    data = json.loads(response.data)
    assert "error" in data

def test_weather_invalid_city(client):
    response = client.get("/weather?city=xyznotacity123")
    assert response.status_code == 404

def test_weather_valid_city(client):
    response = client.get("/weather?city=Johannesburg")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "current" in data
    assert "location" in data
    assert "temperature_c" in data["current"]
    assert "condition" in data["current"]


# ── /forecast endpoint ─────────────────────────

def test_forecast_missing_city(client):
    response = client.get("/forecast")
    assert response.status_code == 400

def test_forecast_valid_city(client):
    response = client.get("/forecast?city=Pretoria")
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "forecast" in data
    assert len(data["forecast"]) == 5
    assert "date" in data["forecast"][0]


# ── Helper function ────────────────────────────

def test_weather_code_clear_sky():
    assert interpret_weather_code(0) == "Clear sky"

def test_weather_code_rain():
    assert interpret_weather_code(61) == "Light rain"

def test_weather_code_unknown():
    assert interpret_weather_code(999) == "Unknown"
