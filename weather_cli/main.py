import typer
import time
from yaspin import yaspin
import requests
from dotenv import load_dotenv
import os
import json

app = typer.Typer()
load_dotenv()

def load_translation():
    lang = os.getenv("TOOL_LANGUAGE", "en")
    try:
        with open(f"locales/{lang}.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Translation file for '{lang}' not found. Falling back to English.")
        with open("locales/en.json", "r", encoding="utf-8") as file:
            return json.load(file)

translations = load_translation()

api_key = os.getenv('API_KEY')
lang = os.getenv('TOOL_LANGUAGE', 'en')

def fetch_weather_data(city: str, api_key: str, lang: str) -> dict:
    """Fetch weather data from WeatherAPI.
    
    Args:
        city: City name to get weather for
        api_key: WeatherAPI key
        lang: Language code for API response
        
    Returns:
        Dictionary containing raw API response data
        
    Raises:
        requests.RequestException: If the API request fails
    """
    url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={city}&lang={lang}"
    res = requests.get(url)
    res.raise_for_status()
    return res.json()

def format_weather_data(api_data: dict, fahrenheit: bool = False) -> dict:
    """Format API response data into a structured weather data dictionary.
    
    Args:
        api_data: Raw API response dictionary
        fahrenheit: Whether to use Fahrenheit (True) or Celsius (False)
        
    Returns:
        Dictionary with formatted weather data
    """
    return {
        "name": api_data["location"]["name"],
        "region": api_data["location"]["region"],
        "country": api_data["location"]["country"],
        "lat": api_data["location"]["lat"],
        "lon": api_data["location"]["lon"],
        "localtime": api_data["location"]["localtime"],
        "temp": api_data["current"]["temp_f"] if fahrenheit else api_data["current"]["temp_c"],
        "feels_like": api_data["current"]["feelslike_f"] if fahrenheit else api_data["current"]["feelslike_c"],
        "unit": "F" if fahrenheit else "C",
        "condition": api_data["current"]["condition"]["text"],
        "humidity": api_data["current"]["humidity"],
        "pressure": api_data["current"]["pressure_mb"],
        "wind_speed": api_data["current"]["wind_kph"],
        "wind_dir": api_data["current"]["wind_dir"],
        "precipitation": api_data["current"]["precip_mm"],
        "uv_index": api_data["current"]["uv"]
    }

def display_weather(weather_data: dict, translations: dict):
    """Display formatted weather information.
    
    Args:
        weather_data: Formatted weather data dictionary
        translations: Translation dictionary for display strings
    """
    print("\n")
    print(translations["weather-info"]["location"].format(**weather_data))
    print(translations["weather-info"]["localtime"].format(**weather_data))
    print(translations["weather-info"]["temperature"].format(**weather_data))
    print(translations["weather-info"]["condition"].format(**weather_data))
    print(translations["weather-info"]["humidity"].format(**weather_data))
    print(translations["weather-info"]["pressure"].format(**weather_data))
    print(translations["weather-info"]["wind"].format(**weather_data))
    print(translations["weather-info"]["precipitation"].format(**weather_data))
    print(translations["weather-info"]["uv"].format(**weather_data))
    print("\n")

@app.command()
def weather(city: str, fahrenheit: bool = typer.Option(False, "--fahrenheit", "-f", help="Display temperature in Fahrenheit")):
    spinner = yaspin()
    spinner.start()
    time.sleep(1)
    spinner.stop()

    data = fetch_weather_data(city, api_key, lang)
    weather_data = format_weather_data(data, fahrenheit)
    display_weather(weather_data, translations)

if __name__ == "__main__":
    app()
