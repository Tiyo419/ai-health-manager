"""Fetch air quality data (using OpenAQ API or mock data)."""

import logging
import random
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def get_aqi_level(aqi: int) -> str:
    """Convert AQI value to level."""
    if aqi <= 50:
        return "good"
    elif aqi <= 100:
        return "moderate"
    elif aqi <= 150:
        return "unhealthy_sensitive"
    elif aqi <= 200:
        return "unhealthy"
    elif aqi <= 300:
        return "very_unhealthy"
    else:
        return "hazardous"


def get_primary_pollutant(pm25: float, pm10: float, o3: float) -> str:
    """Determine primary pollutant."""
    pollutants = [("PM2.5", pm25 * 2), ("PM10", pm10), ("O3", o3)]
    return max(pollutants, key=lambda x: x[1])[0]


def fetch_air_quality(state: Dict[str, Any]) -> Dict[str, Any]:
    """Fetch air quality data for the location.

    In production, this would call OpenAQ API or similar.
    For demo, generates realistic mock data.

    Args:
        state: Current state containing location

    Returns:
        Updated state with air_quality data
    """
    logger.info("[fetch_air_quality] Fetching air quality data")

    location = state.get("location")
    if not location:
        state["api_errors"].append("No location available for air quality query")
        logger.warning("[fetch_air_quality] No location found")
        return state

    lat, lon = location.get("lat", 0), location.get("lon", 0)
    city = location.get("city", "")

    # Generate realistic air quality data based on location and current conditions
    # In production, this would call: https://api.openaq.org/v2/latest?coordinates={lat},{lon}

    # Simulate variations based on city tier (simplified)
    tier1_cities = ["北京市", "上海市", "广州市", "深圳市"]
    base_aqi = random.randint(40, 120) if city in tier1_cities else random.randint(30, 150)

    # Add some daily variation
    hour = datetime.now().hour
    if 8 <= hour <= 10 or 17 <= hour <= 19:  # Rush hours
        base_aqi = int(base_aqi * 1.2)

    pm25 = round(base_aqi * random.uniform(0.5, 0.8), 1)
    pm10 = round(pm25 * random.uniform(1.5, 2.5), 1)
    o3 = round(random.uniform(40, 120), 1)
    no2 = round(random.uniform(20, 80), 1)
    so2 = round(random.uniform(5, 30), 1)
    co = round(random.uniform(0.5, 2.0), 2)

    aqi_data = {
        "aqi": base_aqi,
        "pm25": pm25,
        "pm10": pm10,
        "o3": o3,
        "no2": no2,
        "so2": so2,
        "co": co,
        "level": get_aqi_level(base_aqi),
        "primary_pollutant": get_primary_pollutant(pm25, pm10, o3),
        "timestamp": datetime.now().isoformat(),
    }

    state["air_quality"] = aqi_data

    logger.info(f"[fetch_air_quality] AQI: {base_aqi} ({aqi_data['level']}), PM2.5: {pm25}")

    return state
