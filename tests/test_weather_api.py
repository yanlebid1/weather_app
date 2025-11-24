from fastapi.testclient import TestClient
import pytest
from typing import Dict, Any
from app import app
import storage.files as files_module
from config import CONFIG

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_get_weather_success(client, monkeypatch):
    async def fake_get_city_weather_forecast(city: str, client) -> Dict[str, Any]:
        assert city == "london"
        return {"temp": 280.32, "description": "clear sky"}

    monkeypatch.setattr("services.weather_service.get_city_weather_forecast", fake_get_city_weather_forecast)

    response = client.get("/weather", params={"city": "London"})

    assert response.status_code == 200
    
    body = response.json()
    assert body["city"] == "london"
    assert body["data"] == {"temp": 280.32, "description": "clear sky"}


def test_get_weather_empty_city_rejected(client):
    response = client.get("/weather", params={"city": "  "})
    assert response.status_code == 422
    
    data = response.json()
    assert data["detail"] == "City query must not be empty"


def test_rate_limit_triggered(client, monkeypatch):
    async def fake_get_city_weather_forecast(city: str, client) -> Dict[str, Any]:
        return {"temp": 280.32, "description": "clear sky"}

    monkeypatch.setattr("services.weather_service.get_city_weather_forecast", fake_get_city_weather_forecast)

    status_codes = []
    for _ in range(10):
        r = client.get("/weather", params={"city": "London"})
        status_codes.append(r.status_code)

    assert 429 in status_codes

def test_save_city_weather_data_creates_file(tmp_path, monkeypatch):
    monkeypatch.setattr("storage.files.os.getcwd", lambda: str(tmp_path))

    city = "london"
    payload = {"temp": 280.32}

    files_module.save_city_weather_data(city, payload)

    data_dir = tmp_path / CONFIG.WEATHER_DATA_FOLDER
    assert data_dir.is_dir()

    files = list(data_dir.iterdir())
    assert len(files) == 1

    saved_file = files[0]
    assert city in saved_file.name
    assert saved_file.suffix == ".json"

    contents = saved_file.read_text(encoding="utf-8")
    assert '"temp": 280.32' in contents


# Forecast endpoint tests
def test_get_forecast_success(client, monkeypatch):
    async def fake_get_city_forecast(city: str, client) -> Dict[str, Any]:
        assert city == "london"
        return {
            "cod": "200",
            "message": 0,
            "cnt": 40,
            "list": [
                {
                    "dt": 1599735600,
                    "main": {
                        "temp": 292.05,
                        "feels_like": 289.68,
                        "temp_min": 286.3,
                        "temp_max": 292.77,
                        "pressure": 1023,
                        "humidity": 40
                    },
                    "weather": [
                        {
                            "id": 800,
                            "main": "Clear",
                            "description": "clear sky",
                            "icon": "01d"
                        }
                    ],
                    "dt_txt": "2020-09-09 12:00:00"
                }
            ],
            "city": {
                "id": 2643743,
                "name": "London",
                "coord": {"lat": 51.5085, "lon": -0.1257},
                "country": "GB",
                "timezone": 3600,
                "population": 1000000
            }
        }

    monkeypatch.setattr("services.weather_service.get_city_forecast", fake_get_city_forecast)

    response = client.get("/forecast", params={"city": "London"})

    assert response.status_code == 200
    
    body = response.json()
    assert body["city"] == "london"
    assert "data" in body
    assert body["data"]["cod"] == "200"
    assert "list" in body["data"]
    assert len(body["data"]["list"]) == 1
    assert body["data"]["list"][0]["main"]["temp"] == 292.05


def test_get_forecast_empty_city_rejected(client):
    response = client.get("/forecast", params={"city": "  "})
    assert response.status_code == 422
    
    data = response.json()
    assert data["detail"] == "City query must not be empty"


def test_forecast_rate_limit_triggered(client, monkeypatch):
    async def fake_get_city_forecast(city: str, client) -> Dict[str, Any]:
        return {
            "cod": "200",
            "list": [],
            "city": {"name": "London"}
        }

    monkeypatch.setattr("services.weather_service.get_city_forecast", fake_get_city_forecast)

    status_codes = []
    for _ in range(10):
        r = client.get("/forecast", params={"city": "London"})
        status_codes.append(r.status_code)

    assert 429 in status_codes
