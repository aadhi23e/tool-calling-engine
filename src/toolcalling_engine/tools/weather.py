
from toolcalling_engine.schemas.tools import WeatherArguments


WEATHER_DATA = {
    "chennai": {
        "temperature": 32,
        "condition": "Sunny",
        "humidity": 65,
    },
    "mumbai": {
        "temperature": 29,
        "condition": "Cloudy",
        "humidity": 78,
    },
    "delhi": {
        "temperature": 25,
        "condition": "Clear",
        "humidity": 45,
    },
}


def get_weather(city: str) -> dict:
    arguments = WeatherArguments(city=city)

    normalized_city = arguments.city.strip().lower()

    if not normalized_city:
        raise ValueError("City cannot be empty.")

    weather = WEATHER_DATA.get(normalized_city)

    if weather is None:
        raise ValueError(f"Weather data unavailable for {city}.")

    return {
        "city": arguments.city.strip(),
        **weather,
    }
