from flask import Flask, jsonify, request
import requests
import os
from datetime import datetime

app = Flask(__name__)

# Using Open-Meteo API (free, no key needed) + Geocoding API
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_coordinates(city: str):
    """Convert a city name to latitude/longitude using the free geocoding API."""
    try:
        params = {"name": city, "count": 1, "language": "en", "format": "json"}
        response = requests.get(GEOCODING_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Geocoding service unavailable: {e}") from e

    if not data.get("results"):
        return None

    result = data["results"][0]
    return {
        "name": result["name"],
        "country": result.get("country", ""),
        "latitude": result["latitude"],
        "longitude": result["longitude"],
    }


def get_weather(latitude: float, longitude: float):
    """Fetch current weather data for given coordinates."""
    try:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "weather_code",
                "wind_speed_10m",
                "precipitation",
            ],
            "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum"],
            "timezone": "auto",
            "forecast_days": 5,
        }
        response = requests.get(WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Weather service unavailable: {e}") from e


def interpret_weather_code(code: int) -> str:
    """Map WMO weather codes to human-readable descriptions."""
    codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Icy fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Heavy drizzle",
        61: "Light rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Light showers",
        81: "Moderate showers",
        82: "Heavy showers",
        95: "Thunderstorm",
        99: "Thunderstorm with hail",
    }
    return codes.get(code, "Unknown")


# ──────────────────────────────────────────────
# Routes
# ──────────────────────────────────────────────

@app.route("/")
def index():
    """API root — returns available endpoints."""
    return jsonify({
        "message": "Welcome to the Weather API 🌤️",
        "version": "1.0.0",
        "author": "Lethabo Sekgobela",
        "endpoints": {
            "GET /weather?city=<name>": "Current weather for a city",
            "GET /forecast?city=<name>": "5-day forecast for a city",
            "GET /health": "Health check",
        },
    })


@app.route("/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


@app.route("/weather")
def current_weather():
    """
    Get current weather for a city.
    Query param: city (required)
    Example: /weather?city=Johannesburg
    """
    city = request.args.get("city", "").strip()

    if not city:
        return jsonify({"error": "Missing required parameter: city"}), 400

    try:
        location = get_coordinates(city)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    if not location:
        return jsonify({"error": f"City '{city}' not found"}), 404

    try:
        data = get_weather(location["latitude"], location["longitude"])
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    current = data["current"]

    return jsonify({
        "location": {
            "city": location["name"],
            "country": location["country"],
            "latitude": location["latitude"],
            "longitude": location["longitude"],
        },
        "current": {
            "temperature_c": current["temperature_2m"],
            "feels_like_c": current["apparent_temperature"],
            "humidity_percent": current["relative_humidity_2m"],
            "wind_speed_kmh": current["wind_speed_10m"],
            "precipitation_mm": current["precipitation"],
            "condition": interpret_weather_code(current["weather_code"]),
        },
        "retrieved_at": datetime.utcnow().isoformat(),
    })


@app.route("/forecast")
def forecast():
    """
    Get 5-day forecast for a city.
    Query param: city (required)
    Example: /forecast?city=Cape Town
    """
    city = request.args.get("city", "").strip()

    if not city:
        return jsonify({"error": "Missing required parameter: city"}), 400

    try:
        location = get_coordinates(city)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    if not location:
        return jsonify({"error": f"City '{city}' not found"}), 404

    try:
        data = get_weather(location["latitude"], location["longitude"])
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    daily = data["daily"]

    forecast_days = []
    for i in range(len(daily["time"])):
        forecast_days.append({
            "date": daily["time"][i],
            "max_temp_c": daily["temperature_2m_max"][i],
            "min_temp_c": daily["temperature_2m_min"][i],
            "precipitation_mm": daily["precipitation_sum"][i],
        })

    return jsonify({
        "location": {
            "city": location["name"],
            "country": location["country"],
        },
        "forecast": forecast_days,
        "retrieved_at": datetime.utcnow().isoformat(),
    })


# ──────────────────────────────────────────────
# Error handlers
# ──────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
