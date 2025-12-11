import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock
import requests
from weather_cli.main import (
    load_translation,
    fetch_weather_data,
    format_weather_data,
    display_weather
)


class TestLoadTranslation:
    """Tests for load_translation() function in main.py."""
    
    def test_load_translation_success(self, temp_locales_dir, monkeypatch):
        """Test successful loading of existing language file."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "en")
            
            result = load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            assert "weather-info" in result
            assert result["menu-setup"]["message"] == "Select an option"
        finally:
            os.chdir(original_cwd)
    
    def test_load_translation_fallback_to_english(self, temp_locales_dir, monkeypatch):
        """Test fallback to English when language file doesn't exist."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "nonexistent")
            
            result = load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            assert "weather-info" in result
            # Should fall back to English
            assert result["menu-setup"]["message"] == "Select an option"
        finally:
            os.chdir(original_cwd)
    
    def test_load_translation_different_language(self, temp_locales_dir, monkeypatch):
        """Test loading different language file."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "es")
            
            result = load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            # Spanish translation should have Spanish text
            assert result["menu-setup"]["message"] == "Seleccione una opción"
        finally:
            os.chdir(original_cwd)


class TestFetchWeatherData:
    """Tests for fetch_weather_data() function."""
    
    def test_fetch_weather_data_success(self, mock_api_response, mocker):
        """Test successful API data fetching."""
        mock_response = Mock()
        mock_response.json.return_value = mock_api_response
        mock_response.raise_for_status = Mock()
        
        mock_get = mocker.patch("weather_cli.main.requests.get", return_value=mock_response)
        
        result = fetch_weather_data("New York", "test_key", "en")
        
        assert result == mock_api_response
        mock_get.assert_called_once()
        mock_response.raise_for_status.assert_called_once()
    
    def test_fetch_weather_data_api_error(self, mocker):
        """Test handling of API errors."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("API Error")
        
        mocker.patch("weather_cli.main.requests.get", return_value=mock_response)
        
        with pytest.raises(requests.HTTPError):
            fetch_weather_data("New York", "test_key", "en")
    
    def test_fetch_weather_data_network_error(self, mocker):
        """Test handling of network errors."""
        mocker.patch("weather_cli.main.requests.get", side_effect=requests.ConnectionError("Network error"))
        
        with pytest.raises(requests.ConnectionError):
            fetch_weather_data("New York", "test_key", "en")
    
    def test_fetch_weather_data_url_construction(self, mock_api_response, mocker):
        """Test that URL is constructed correctly."""
        mock_response = Mock()
        mock_response.json.return_value = mock_api_response
        mock_response.raise_for_status = Mock()
        
        mock_get = mocker.patch("weather_cli.main.requests.get", return_value=mock_response)
        
        fetch_weather_data("London", "my_api_key", "fr")
        
        call_args = mock_get.call_args
        assert call_args is not None
        url = call_args[0][0]
        assert "api.weatherapi.com" in url
        assert "my_api_key" in url
        assert "London" in url
        assert "fr" in url


class TestFormatWeatherData:
    """Tests for format_weather_data() function."""
    
    def test_format_weather_data_celsius(self, mock_api_response):
        """Test formatting with Celsius (default)."""
        result = format_weather_data(mock_api_response, fahrenheit=False)
        
        assert result["temp"] == 15.0  # temp_c
        assert result["feels_like"] == 14.0  # feelslike_c
        assert result["unit"] == "C"
        assert result["name"] == "New York"
        assert result["condition"] == "Partly cloudy"
        assert result["humidity"] == 65
    
    def test_format_weather_data_fahrenheit(self, mock_api_response):
        """Test formatting with Fahrenheit."""
        result = format_weather_data(mock_api_response, fahrenheit=True)
        
        assert result["temp"] == 59.0  # temp_f
        assert result["feels_like"] == 57.2  # feelslike_f
        assert result["unit"] == "F"
        assert result["name"] == "New York"
    
    def test_format_weather_data_structure(self, mock_api_response):
        """Test that weather_data has all required fields."""
        result = format_weather_data(mock_api_response, fahrenheit=False)
        
        required_fields = [
            "name", "region", "country", "lat", "lon", "localtime",
            "temp", "feels_like", "unit", "condition", "humidity",
            "pressure", "wind_speed", "wind_dir", "precipitation", "uv_index"
        ]
        
        for field in required_fields:
            assert field in result, f"Missing field: {field}"
    
    def test_format_weather_data_all_fields(self, mock_api_response):
        """Test that all fields are correctly extracted."""
        result = format_weather_data(mock_api_response, fahrenheit=False)
        
        assert result["name"] == "New York"
        assert result["region"] == "New York"
        assert result["country"] == "United States of America"
        assert result["lat"] == 40.71
        assert result["lon"] == -74.01
        assert result["localtime"] == "2024-01-15 12:00"
        assert result["condition"] == "Partly cloudy"
        assert result["humidity"] == 65
        assert result["pressure"] == 1013.0
        assert result["wind_speed"] == 12.0
        assert result["wind_dir"] == "NW"
        assert result["precipitation"] == 0.0
        assert result["uv_index"] == 5.0


class TestTemperatureUnits:
    """Tests for temperature unit conversion."""
    
    def test_celsius_display_default(self, mock_api_response):
        """Test Celsius display (default)."""
        result = format_weather_data(mock_api_response, fahrenheit=False)
        
        assert result["unit"] == "C"
        assert result["temp"] == mock_api_response["current"]["temp_c"]
        assert result["feels_like"] == mock_api_response["current"]["feelslike_c"]
    
    def test_fahrenheit_display_with_flag(self, mock_api_response):
        """Test Fahrenheit display (with flag)."""
        result = format_weather_data(mock_api_response, fahrenheit=True)
        
        assert result["unit"] == "F"
        assert result["temp"] == mock_api_response["current"]["temp_f"]
        assert result["feels_like"] == mock_api_response["current"]["feelslike_f"]
    
    def test_unit_field_celsius(self, mock_api_response):
        """Test unit field is 'C' for Celsius."""
        result = format_weather_data(mock_api_response, fahrenheit=False)
        assert result["unit"] == "C"
    
    def test_unit_field_fahrenheit(self, mock_api_response):
        """Test unit field is 'F' for Fahrenheit."""
        result = format_weather_data(mock_api_response, fahrenheit=True)
        assert result["unit"] == "F"
    
    def test_both_temp_and_feels_like_conversion(self, mock_api_response):
        """Test both temp and feels_like are converted correctly."""
        celsius_result = format_weather_data(mock_api_response, fahrenheit=False)
        fahrenheit_result = format_weather_data(mock_api_response, fahrenheit=True)
        
        assert celsius_result["temp"] != fahrenheit_result["temp"]
        assert celsius_result["feels_like"] != fahrenheit_result["feels_like"]
        assert celsius_result["unit"] == "C"
        assert fahrenheit_result["unit"] == "F"


class TestDisplayWeather:
    """Tests for display_weather() function."""
    
    def test_display_weather_output(self, mock_translation, capsys):
        """Test that display_weather outputs formatted text."""
        weather_data = {
            "name": "New York",
            "region": "New York",
            "country": "USA",
            "lat": 40.71,
            "lon": -74.01,
            "localtime": "2024-01-15 12:00",
            "temp": 15.0,
            "feels_like": 14.0,
            "unit": "C",
            "condition": "Partly cloudy",
            "humidity": 65,
            "pressure": 1013.0,
            "wind_speed": 12.0,
            "wind_dir": "NW",
            "precipitation": 0.0,
            "uv_index": 5.0
        }
        
        display_weather(weather_data, mock_translation)
        
        captured = capsys.readouterr()
        assert "New York" in captured.out
        assert "15.0°C" in captured.out or "15°C" in captured.out
        assert "Partly cloudy" in captured.out
        assert "65%" in captured.out
    
    def test_display_weather_all_fields(self, mock_translation, capsys):
        """Test that all weather fields are displayed."""
        weather_data = {
            "name": "London",
            "region": "England",
            "country": "United Kingdom",
            "lat": 51.51,
            "lon": -0.13,
            "localtime": "2024-01-15 15:00",
            "temp": 10.0,
            "feels_like": 9.0,
            "unit": "C",
            "condition": "Sunny",
            "humidity": 50,
            "pressure": 1020.0,
            "wind_speed": 8.0,
            "wind_dir": "SW",
            "precipitation": 0.0,
            "uv_index": 3.0
        }
        
        display_weather(weather_data, mock_translation)
        
        captured = capsys.readouterr()
        output = captured.out
        
        # Check that all major fields appear in output
        assert "London" in output
        assert "10" in output or "10.0" in output
        assert "Sunny" in output
        assert "50" in output
        assert "1020" in output or "1020.0" in output


class TestErrorHandling:
    """Tests for error handling."""
    
    def test_fetch_weather_data_missing_api_key(self, mocker):
        """Test behavior with missing API key (should still make request)."""
        mock_response = Mock()
        mock_response.json.return_value = {"error": {"message": "API key not provided"}}
        mock_response.raise_for_status = Mock()
        
        mocker.patch("weather_cli.main.requests.get", return_value=mock_response)
        
        # Should not raise error until raise_for_status is called
        result = fetch_weather_data("New York", "", "en")
        assert "error" in result
    
    def test_format_weather_data_missing_fields(self):
        """Test handling of missing required fields in API response."""
        incomplete_data = {
            "location": {
                "name": "Test City"
            },
            "current": {
                "temp_c": 20.0
            }
        }
        
        with pytest.raises(KeyError):
            format_weather_data(incomplete_data, fahrenheit=False)
    
    def test_display_weather_missing_translation_keys(self, capsys):
        """Test handling of missing translation keys."""
        weather_data = {
            "name": "Test",
            "region": "Test",
            "country": "Test",
            "lat": 0.0,
            "lon": 0.0,
            "localtime": "2024-01-15 12:00",
            "temp": 20.0,
            "feels_like": 19.0,
            "unit": "C",
            "condition": "Test",
            "humidity": 50,
            "pressure": 1000.0,
            "wind_speed": 10.0,
            "wind_dir": "N",
            "precipitation": 0.0,
            "uv_index": 5.0
        }
        
        incomplete_translations = {
            "weather-info": {
                "location": "Location: {name}"
            }
        }
        
        # Should raise KeyError for missing translation keys
        with pytest.raises(KeyError):
            display_weather(weather_data, incomplete_translations)
    
    def test_fetch_weather_data_timeout(self, mocker):
        """Test handling of request timeout."""
        mocker.patch("weather_cli.main.requests.get", side_effect=requests.Timeout("Request timeout"))
        
        with pytest.raises(requests.Timeout):
            fetch_weather_data("New York", "test_key", "en")
    
    def test_fetch_weather_data_invalid_json(self, mocker):
        """Test handling of invalid JSON response."""
        mock_response = Mock()
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_response.raise_for_status = Mock()
        
        mocker.patch("weather_cli.main.requests.get", return_value=mock_response)
        
        with pytest.raises(ValueError):
            fetch_weather_data("New York", "test_key", "en")

