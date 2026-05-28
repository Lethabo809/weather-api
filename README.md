# 🌤️ Weather REST API

A lightweight REST API built with **Python** and **Flask** that returns real-time weather data and 5-day forecasts for any city in the world. Powered by the free [Open-Meteo API](https://open-meteo.com/) — no API key required.

---

## Features

- **Current weather** — temperature, feels-like, humidity, wind speed, precipitation, and condition
- **5-day forecast** — daily max/min temperatures and precipitation totals
- **No API key needed** — uses the open-access Open-Meteo API
- **Clean JSON responses** — structured, easy to consume
- **Error handling** — proper HTTP status codes and error messages
- **Unit tested** — test suite included with pytest

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Framework | Flask 3.0 |
| HTTP Client | Requests |
| Weather Data | Open-Meteo API |
| Geocoding | Open-Meteo Geocoding API |
| Testing | Pytest |

---

## Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/weather-api.git
cd weather-api
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the server
```bash
python app.py
```

Server starts at `http://localhost:5000`

---

## API Endpoints

### `GET /`
Returns a list of all available endpoints.

```json
{
  "message": "Welcome to the Weather API 🌤️",
  "version": "1.0.0",
  "endpoints": { ... }
}
```

---

### `GET /weather?city=<name>`
Returns current weather conditions for the given city.

**Example request:**
```
GET /weather?city=Johannesburg
```

**Example response:**
```json
{
  "location": {
    "city": "Johannesburg",
    "country": "South Africa",
    "latitude": -26.2023,
    "longitude": 28.0436
  },
  "current": {
    "temperature_c": 22.4,
    "feels_like_c": 21.8,
    "humidity_percent": 45,
    "wind_speed_kmh": 14.2,
    "precipitation_mm": 0.0,
    "condition": "Partly cloudy"
  },
  "retrieved_at": "2024-11-01T10:30:00"
}
```

---

### `GET /forecast?city=<name>`
Returns a 5-day daily forecast for the given city.

**Example request:**
```
GET /forecast?city=Cape Town
```

**Example response:**
```json
{
  "location": {
    "city": "Cape Town",
    "country": "South Africa"
  },
  "forecast": [
    {
      "date": "2024-11-01",
      "max_temp_c": 28.1,
      "min_temp_c": 16.4,
      "precipitation_mm": 0.0
    },
    ...
  ],
  "retrieved_at": "2024-11-01T10:30:00"
}
```

---

### `GET /health`
Health check endpoint — useful for deployment monitoring.

```json
{
  "status": "ok",
  "timestamp": "2024-11-01T10:30:00"
}
```

---

## Running Tests

```bash
pip install pytest
pytest test_app.py -v
```

---

## Project Structure

```
weather-api/
├── app.py              # Main Flask application
├── test_app.py         # Unit tests
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

---

## Author

**Lethabo Sekgobela**  
BSc Computer Science — University of the Witwatersrand  
[GitHub](https://github.com/YOUR_USERNAME) · [LinkedIn](https://linkedin.com/in/YOUR_PROFILE)

---

## License

MIT License — free to use and modify.
