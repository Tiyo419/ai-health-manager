"""Fetch weather data (using OpenWeatherMap API or mock data)."""

import logging
import random
from typing import Dict, Any, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


WEATHER_DESCRIPTIONS = {
    0: "晴朗",
    1: "多云",
    2: "阴天",
    3: "小雨",
    4: "中雨",
    5: "大雨",
    6: "雷阵雨",
    7: "雪",
    8: "雾",
}


def get_weather_desc(code: int) -> str:
    """Get weather description from code."""
    return WEATHER_DESCRIPTIONS.get(code, "多云")


def generate_forecast(base_temp: float) -> List[Dict[str, Any]]:
    """Generate 5-day weather forecast."""
    forecast = []
    for i in range(1, 6):
        date = datetime.now() + timedelta(days=i)
        temp_variation = random.uniform(-5, 5)
        weather_code = random.randint(0, 5)

        forecast.append({
            "date": date.strftime("%Y-%m-%d"),
            "weekday": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][date.weekday()],
            "temp_high": round(base_temp + temp_variation + random.uniform(3, 8), 1),
            "temp_low": round(base_temp + temp_variation - random.uniform(3, 8), 1),
            "weather_code": weather_code,
            "weather_desc": get_weather_desc(weather_code),
            "precipitation_probability": random.randint(0, 80),
        })

    return forecast


def fetch_weather(state: Dict[str, Any]) -> Dict[str, Any]:
    """Fetch weather data for the location.

    In production, this would call OpenWeatherMap API.
    For demo, generates realistic mock data.

    Args:
        state: Current state containing location

    Returns:
        Updated state with weather data
    """
    logger.info("[fetch_weather] Fetching weather data")

    location = state.get("location")
    if not location:
        state["api_errors"].append("No location available for weather query")
        logger.warning("[fetch_weather] No location found")
        return state

    lat, lon = location.get("lat", 0), location.get("lon", 0)
    city = location.get("city", "")

    # In production, call: https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}
    # and: https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}

    # Generate realistic weather based on location (simplified)
    # Northern cities tend to be cooler
    base_temp = 15.0  # Default spring temperature
    if "北京" in city or "西安" in city:
        base_temp = random.uniform(10, 20)
    elif "广州" in city or "深圳" in city:
        base_temp = random.uniform(22, 30)
    elif "上海" in city or "杭州" in city:
        base_temp = random.uniform(15, 25)
    elif "成都" in city or "重庆" in city:
        base_temp = random.uniform(16, 24)

    weather_code = random.randint(0, 5)
    temp = round(base_temp + random.uniform(-2, 2), 1)

    weather_data = {
        "temperature": temp,
        "feels_like": round(temp + random.uniform(-3, 3), 1),
        "humidity": random.randint(40, 85),
        "pressure": random.randint(1000, 1025),
        "wind_speed": round(random.uniform(1, 15), 1),
        "wind_direction": random.choice(["北", "东北", "东", "东南", "南", "西南", "西", "西北"]),
        "visibility": random.randint(8000, 20000),
        "uv_index": random.randint(1, 10),
        "weather_code": weather_code,
        "weather_description": get_weather_desc(weather_code),
        "precipitation_probability": random.randint(0, 60),
        "forecast": generate_forecast(base_temp),
        "timestamp": datetime.now().isoformat(),
    }

    state["weather"] = weather_data

    logger.info(f"[fetch_weather] Weather: {weather_data['temperature']}°C, {weather_data['weather_description']}, "
                f"UV: {weather_data['uv_index']}")

    return state
