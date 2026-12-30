from django.conf import settings

from .http import UpstreamError, get_json

# OpenWeather 날씨 이름 → 화면에서 쓰는 날씨 8종
CONDITIONS = {
    "Clear": "clear", "Clouds": "clouds", "Rain": "rain", "Snow": "snow",
    "Drizzle": "drizzle", "Thunderstorm": "thunderstorm", "Squall": "thunderstorm",
    "Mist": "mist", "Fog": "mist", "Haze": "mist",
    "Dust": "dust", "Sand": "dust", "Ash": "dust", "Smoke": "dust",
}


def current():
    """서울의 현재 날씨."""
    if not settings.WEATHER_API_KEY:
        return {"condition": "rain", "temperature": "18.0°C"}
    data = get_json(
        "https://api.openweathermap.org/data/2.5/weather",
        {"q": "Seoul", "appid": settings.WEATHER_API_KEY, "units": "metric"},
    )
    try:
        return {
            "condition": CONDITIONS.get(data["weather"][0]["main"], "clear"),
            "temperature": f"{data['main']['temp']:.1f}°C",
        }
    except (KeyError, IndexError, TypeError, ValueError):
        raise UpstreamError("날씨 응답 형식 오류") from None
