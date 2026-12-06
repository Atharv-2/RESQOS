
import requests
import math


def get_weather(latitude, longitude):
    """Fetch the next 24 hours of weather forecast from Open-Meteo."""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "precipitation,precipitation_probability,temperature_2m",
        "forecast_hours": 24
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()

    if "hourly" not in data:
        raise ValueError("Hourly weather data is unavailable.")

    return data["hourly"]


def summarize_weather(weather_data):
    """Summarize rainfall and temperature over the next 24 forecast hours."""

    precipitation = weather_data.get("precipitation", [])
    rain_probability = weather_data.get("precipitation_probability", [])
    temperatures = weather_data.get("temperature_2m", [])

    if len(precipitation) != 24:
        raise ValueError(
            f"Expected 24 hourly precipitation values, received {len(precipitation)}."
        )

    if any(
        value is None
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        for value in precipitation
    ):
        raise ValueError("Precipitation data contains missing or invalid values.")

    if len(temperatures) != 24:
        raise ValueError(
            f"Expected 24 hourly temperature values, received {len(temperatures)}."
        )

    if any(
        value is None
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        for value in temperatures
    ):
        raise ValueError("Temperature data contains missing or invalid values.")

    total_rainfall = sum(precipitation)
    max_hourly_rainfall = max(precipitation)
    average_temperature = sum(temperatures) / len(temperatures)

    valid_probabilities = [
        value for value in rain_probability
        if isinstance(value, (int, float)) and math.isfinite(value)
    ]

    max_rain_probability = (
        max(valid_probabilities) if valid_probabilities else None
    )

    return {
        "total_rainfall": round(total_rainfall, 2),
        "max_hourly_rainfall": round(max_hourly_rainfall, 2),
        "max_rain_probability": max_rain_probability,
        "average_temperature": round(average_temperature, 1)
    }
