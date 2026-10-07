import requests


def weather_description(code):
    descriptions = {
        0: "Clear",
        1: "Mostly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Fog",
        51: "Light drizzle",
        53: "Drizzle",
        55: "Heavy drizzle",
        61: "Light rain",
        63: "Rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Rain showers",
        82: "Heavy showers",
        95: "Thunderstorm",
    }

    return descriptions.get(code, "Unknown")


def fetch_weather(latitude, longitude, timezone="auto"):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "apparent_temperature,"
            "weather_code"
        ),
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "timezone": timezone,
        "forecast_days": 1,
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        current = data["current"]
        daily = data["daily"]

        return {
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "condition": weather_description(
                current["weather_code"]
            ),
            "high": daily["temperature_2m_max"][0],
            "low": daily["temperature_2m_min"][0],
            "rain_probability": (
                daily["precipitation_probability_max"][0]
            ),
        }

    except requests.exceptions.RequestException as error:
        print(f"Weather request failed: {error}")
        return None