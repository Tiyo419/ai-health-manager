"""Resolve user location from query."""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Simple city database (can be expanded or use external API)
CITY_DATABASE = {
    # Major Chinese cities
    "北京": {"city": "北京市", "country": "中国", "lat": 39.9042, "lon": 116.4074, "timezone": "Asia/Shanghai"},
    "beijing": {"city": "北京市", "country": "中国", "lat": 39.9042, "lon": 116.4074, "timezone": "Asia/Shanghai"},
    "上海": {"city": "上海市", "country": "中国", "lat": 31.2304, "lon": 121.4737, "timezone": "Asia/Shanghai"},
    "shanghai": {"city": "上海市", "country": "中国", "lat": 31.2304, "lon": 121.4737, "timezone": "Asia/Shanghai"},
    "广州": {"city": "广州市", "country": "中国", "lat": 23.1291, "lon": 113.2644, "timezone": "Asia/Shanghai"},
    "guangzhou": {"city": "广州市", "country": "中国", "lat": 23.1291, "lon": 113.2644, "timezone": "Asia/Shanghai"},
    "深圳": {"city": "深圳市", "country": "中国", "lat": 22.5431, "lon": 114.0579, "timezone": "Asia/Shanghai"},
    "shenzhen": {"city": "深圳市", "country": "中国", "lat": 22.5431, "lon": 114.0579, "timezone": "Asia/Shanghai"},
    "杭州": {"city": "杭州市", "country": "中国", "lat": 30.2741, "lon": 120.1551, "timezone": "Asia/Shanghai"},
    "hangzhou": {"city": "杭州市", "country": "中国", "lat": 30.2741, "lon": 120.1551, "timezone": "Asia/Shanghai"},
    "成都": {"city": "成都市", "country": "中国", "lat": 30.5728, "lon": 104.0668, "timezone": "Asia/Shanghai"},
    "chengdu": {"city": "成都市", "country": "中国", "lat": 30.5728, "lon": 104.0668, "timezone": "Asia/Shanghai"},
    "西安": {"city": "西安市", "country": "中国", "lat": 34.3416, "lon": 108.9398, "timezone": "Asia/Shanghai"},
    "xian": {"city": "西安市", "country": "中国", "lat": 34.3416, "lon": 108.9398, "timezone": "Asia/Shanghai"},
    "武汉": {"city": "武汉市", "country": "中国", "lat": 30.5928, "lon": 114.3055, "timezone": "Asia/Shanghai"},
    "wuhan": {"city": "武汉市", "country": "中国", "lat": 30.5928, "lon": 114.3055, "timezone": "Asia/Shanghai"},
    "南京": {"city": "南京市", "country": "中国", "lat": 32.0603, "lon": 118.7969, "timezone": "Asia/Shanghai"},
    "nanjing": {"city": "南京市", "country": "中国", "lat": 32.0603, "lon": 118.7969, "timezone": "Asia/Shanghai"},
    "重庆": {"city": "重庆市", "country": "中国", "lat": 29.5630, "lon": 106.5516, "timezone": "Asia/Shanghai"},
    "chongqing": {"city": "重庆市", "country": "中国", "lat": 29.5630, "lon": 106.5516, "timezone": "Asia/Shanghai"},
}


def resolve_location(state: Dict[str, Any]) -> Dict[str, Any]:
    """Resolve location from user query.

    Extracts location from user message or uses default location.
    Updates state with location information.

    Args:
        state: Current state containing user_message

    Returns:
        Updated state with location info
    """
    logger.info("[resolve_location] Resolving user location")

    user_message = state.get("user_message", "")
    location_query = state.get("location_query", "")

    # Use location_query if provided, otherwise extract from message
    query = location_query or user_message

    # Try to find city in the query
    location = None
    query_lower = query.lower()

    # Check city database
    for city_key, city_info in CITY_DATABASE.items():
        if city_key in query_lower:
            location = city_info.copy()
            logger.info(f"[resolve_location] Found location: {location['city']}")
            break

    # Default to Beijing if no location found
    if location is None:
        location = CITY_DATABASE["北京"].copy()
        logger.info(f"[resolve_location] Using default location: {location['city']}")

    # Update state
    state["location"] = location

    logger.info(f"[resolve_location] Location resolved: {location['city']} ({location['lat']}, {location['lon']})")

    return state