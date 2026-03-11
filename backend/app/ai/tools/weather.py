"""Weather tools: get weather forecast for specified location and date."""

import httpx
from datetime import datetime, timedelta
from typing import Any

from app.ai.tools.base import Tool
from app.application.schema.message import ToolExecutionMessage


# Weather code to description mapping (WMO code)
WEATHER_CODES = {
    0: "晴朗",
    1: "大部分晴朗",
    2: "多云",
    3: "阴天",
    45: "雾",
    48: "白霜雾",
    51: "毛毛雨（轻）",
    53: "毛毛雨（中）",
    55: "毛毛雨（密）",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "冻雨（轻）",
    67: "冻雨（重）",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "雪粒",
    80: "阵雨（轻）",
    81: "阵雨（中）",
    82: "阵雨（大）",
    85: "阵雪（轻）",
    86: "阵雪（重）",
    95: "雷暴",
    96: "雷暴伴有冰雹（轻）",
    99: "雷暴伴有冰雹（重）",
}


def _get_weather_description(code: int) -> str:
    """Get weather description from WMO code."""
    return WEATHER_CODES.get(code, "未知")


class WeatherTool(Tool):
    """Get weather forecast for specified location and date using Open-Meteo API."""

    def __init__(self):
        self.geo_api_base = "https://geocoding-api.open-meteo.com/v1/search"
        self.weather_api_base = "https://api.open-meteo.com/v1/forecast"

    @property
    def name(self) -> str:
        return "get_weather"

    @property
    def description(self) -> str:
        return "获取指定地点和日期的天气预报，包括温度、天气状况、降水概率和风速等信息"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "城市名称，例如: 北京、上海、Tokyo、New York"
                },
                "date": {
                    "type": "string",
                    "description": "查询日期，格式: YYYY-MM-DD，默认为明天",
                    "pattern": r"^\d{4}-\d{2}-\d{2}$"
                },
                "daysOffset": {
                    "type": "integer",
                    "description": "相对今天的天数偏移，0=今天，1=明天，2=后天，最大值为16",
                    "minimum": 0,
                    "maximum": 16
                }
            },
            "required": ["location"]
        }

    async def _get_coordinates(self, location: str) -> tuple[float, float, str, str] | None:
        """Get coordinates for location using geocoding API."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                params = {
                    "name": location,
                    "count": 1,
                    "language": "zh",
                    "format": "json"
                }
                response = await client.get(self.geo_api_base, params=params)
                response.raise_for_status()
                data = response.json()

                if not data.get("results"):
                    return None

                result = data["results"][0]
                return (
                    result["latitude"],
                    result["longitude"],
                    result.get("name", location),
                    result.get("country", "")
                )
        except Exception:
            return None

    async def _get_weather_data(
        self,
        latitude: float,
        longitude: float,
        days_ahead: int
    ) -> dict[str, Any] | None:
        """Get weather forecast data."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Need at least days_ahead + 1 days (today + future days)
                forecast_days = max(days_ahead + 1, 2)

                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "daily": "weathercode,temperature_2m_max,temperature_2m_min,precipitation_probability_max,windspeed_10m_max",
                    "timezone": "auto",
                    "forecast_days": forecast_days
                }
                response = await client.get(self.weather_api_base, params=params)
                response.raise_for_status()
                return response.json()
        except Exception:
            return None

    async def execute(
        self,
        execution_message: ToolExecutionMessage,
        location: str,
        date: str | None = None,
        daysOffset: int | None = None,
        **kwargs: Any
    ) -> str:
        """Execute weather query for location and optional date.

        Args:
            execution_message: The tool execution message containing context
            location: City name (e.g., "北京", "上海", "Tokyo", "New York")
            date: Optional specific date in YYYY-MM-DD format
            daysOffset: Optional offset from today (0=today, 1=tomorrow, max=16)

        Returns:
            Formatted weather report string
        """
        # Calculate days offset
        if daysOffset is not None:
            days_ahead = daysOffset
        elif date:
            try:
                target_date = datetime.strptime(date, "%Y-%m-%d").date()
                today = datetime.now().date()
                delta = (target_date - today).days
                if delta < 0:
                    return f"错误：不能查询过去的日期 {date}"
                if delta > 16:
                    return f"错误：{date} 超出天气预报范围（最多支持未来16天）"
                days_ahead = delta
            except ValueError:
                return "错误：日期格式不正确，请使用 YYYY-MM-DD 格式"
        else:
            # Default to tomorrow
            days_ahead = 1

        # Validate offset
        if days_ahead > 16:
            return f"错误：最多支持查询未来16天的天气，当前偏移量为 {days_ahead} 天"

        # Get coordinates
        coords = await self._get_coordinates(location)
        if not coords:
            return f"错误：未找到位置 '{location}'"

        latitude, longitude, location_name, country = coords

        # Get weather data
        weather_data = await self._get_weather_data(latitude, longitude, days_ahead)
        if not weather_data:
            return f"错误：获取天气数据失败"

        try:
            daily = weather_data["daily"]

            # Format response
            date_str = daily["time"][days_ahead]
            weather_code = daily["weathercode"][days_ahead]
            max_temp = daily["temperature_2m_max"][days_ahead]
            min_temp = daily["temperature_2m_min"][days_ahead]
            precip_prob = daily["precipitation_probability_max"][days_ahead]
            wind_speed = daily["windspeed_10m_max"][days_ahead]

            weather_desc = _get_weather_description(weather_code)

            full_location = f"{location_name}, {country}" if country else location_name

            return f"""📍 **{full_location} 的天气预报**

📅 日期: {date_str}

🌤️ 天气状况: {weather_desc}

🌡️ 温度范围: {min_temp}°C ~ {max_temp}°C

💧 降水概率: {precip_prob}%

💨 最大风速: {wind_speed} km/h"""
        except (KeyError, IndexError) as e:
            return f"错误：解析天气数据失败 - {e}"

