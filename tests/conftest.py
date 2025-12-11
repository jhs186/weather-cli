import pytest
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch


@pytest.fixture
def mock_api_response():
    """Fixture providing a sample WeatherAPI response."""
    return {
        "location": {
            "name": "New York",
            "region": "New York",
            "country": "United States of America",
            "lat": 40.71,
            "lon": -74.01,
            "localtime": "2024-01-15 12:00"
        },
        "current": {
            "temp_c": 15.0,
            "temp_f": 59.0,
            "feelslike_c": 14.0,
            "feelslike_f": 57.2,
            "condition": {
                "text": "Partly cloudy"
            },
            "humidity": 65,
            "pressure_mb": 1013.0,
            "wind_kph": 12.0,
            "wind_dir": "NW",
            "precip_mm": 0.0,
            "uv": 5.0
        }
    }


@pytest.fixture
def mock_translation():
    """Fixture providing sample translation data."""
    return {
        "menu-setup": {
            "message": "Select an option",
            "choices": ["API KEY", "Languages"],
            "menu-key": {
                "message": "Create an account at https://www.weatherapi.com/ and get your key",
                "prompt": "Enter your API key:",
                "confirmation": "API Key saved"
            },
            "menu-lang": {
                "message": "Select a language",
                "confirmation": "Language preference saved"
            }
        },
        "weather-info": {
            "location": "📍 Location: {name}, {region}, {country} ({lat}, {lon})",
            "localtime": "🕒 Local Time: {localtime}",
            "temperature": "🌡️ Temperature: {temp}°{unit} (Feels like: {feels_like}°{unit})",
            "condition": "⛅ Condition: {condition}",
            "humidity": "💧 Humidity: {humidity}%",
            "pressure": "⚖️ Pressure: {pressure} mb",
            "wind": "💨 Wind: {wind_speed} km/h {wind_dir}",
            "precipitation": "🌧️ Precipitation: {precipitation} mm",
            "uv": "🔆 UV Index: {uv_index}"
        }
    }


@pytest.fixture
def temp_locales_dir(tmp_path):
    """Fixture creating a temporary locales directory with test translation files."""
    locales_dir = tmp_path / "locales"
    locales_dir.mkdir()
    
    # Create English translation file
    en_file = locales_dir / "en.json"
    en_data = {
        "menu-setup": {
            "message": "Select an option",
            "choices": ["API KEY", "Languages"],
            "menu-key": {
                "message": "Create an account",
                "prompt": "Enter your API key:",
                "confirmation": "API Key saved"
            },
            "menu-lang": {
                "message": "Select a language",
                "confirmation": "Language preference saved"
            }
        },
        "weather-info": {
            "location": "📍 Location: {name}, {region}, {country} ({lat}, {lon})",
            "localtime": "🕒 Local Time: {localtime}",
            "temperature": "🌡️ Temperature: {temp}°{unit} (Feels like: {feels_like}°{unit})",
            "condition": "⛅ Condition: {condition}",
            "humidity": "💧 Humidity: {humidity}%",
            "pressure": "⚖️ Pressure: {pressure} mb",
            "wind": "💨 Wind: {wind_speed} km/h {wind_dir}",
            "precipitation": "🌧️ Precipitation: {precipitation} mm",
            "uv": "🔆 UV Index: {uv_index}"
        }
    }
    with open(en_file, "w", encoding="utf-8") as f:
        json.dump(en_data, f)
    
    # Create Spanish translation file
    es_file = locales_dir / "es.json"
    es_data = {
        "menu-setup": {
            "message": "Seleccione una opción",
            "choices": ["Clave API", "Idiomas"],
            "menu-key": {
                "message": "Cree una cuenta",
                "prompt": "Ingrese su clave API:",
                "confirmation": "Clave API guardada"
            },
            "menu-lang": {
                "message": "Seleccione un idioma",
                "confirmation": "Preferencia de idioma guardada"
            }
        },
        "weather-info": {
            "location": "📍 Ubicación: {name}, {region}, {country} ({lat}, {lon})",
            "localtime": "🕒 Hora local: {localtime}",
            "temperature": "🌡️ Temperatura: {temp}°{unit} (Sensación térmica: {feels_like}°{unit})",
            "condition": "⛅ Condición: {condition}",
            "humidity": "💧 Humedad: {humidity}%",
            "pressure": "⚖️ Presión: {pressure} mb",
            "wind": "💨 Viento: {wind_speed} km/h {wind_dir}",
            "precipitation": "🌧️ Precipitación: {precipitation} mm",
            "uv": "🔆 Índice UV: {uv_index}"
        }
    }
    with open(es_file, "w", encoding="utf-8") as f:
        json.dump(es_data, f)
    
    return locales_dir


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Fixture to set mock environment variables."""
    monkeypatch.setenv("API_KEY", "test_api_key_12345")
    monkeypatch.setenv("TOOL_LANGUAGE", "en")
    return {
        "API_KEY": "test_api_key_12345",
        "TOOL_LANGUAGE": "en"
    }


@pytest.fixture
def mock_requests_get(mocker):
    """Fixture to mock requests.get calls."""
    mock_get = mocker.patch("weather_cli.main.requests.get")
    return mock_get

