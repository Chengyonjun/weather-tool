"""
工具函数模块

提供坐标验证、天气码转换、输出格式化等辅助功能。
"""

from typing import Optional, Tuple

# WMO天气码对照表
WEATHER_CODE_MAP = {
    0: "晴天",
    1: "大部晴朗",
    2: "多云",
    3: "阴天",
    45: "雾",
    48: "沉积雾凇",
    51: "小毛毛雨",
    53: "中毛毛雨",
    55: "大毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    80: "小阵雨",
    81: "中阵雨",
    82: "大阵雨",
    95: "雷暴",
    96: "雷暴伴小冰雹",
    99: "雷暴伴大冰雹",
}


def validate_coordinates(latitude: float, longitude: float) -> Tuple[bool, Optional[str]]:
    """
    验证经纬度坐标是否合法

    Args:
        latitude:  纬度 (-90 ~ 90)
        longitude: 经度 (-180 ~ 180)

    Returns:
        (是否合法, 错误信息)
    """
    if not isinstance(latitude, (int, float)):
        return False, "纬度必须是数值类型"
    if not isinstance(longitude, (int, float)):
        return False, "经度必须是数值类型"
    if latitude < -90 or latitude > 90:
        return False, f"纬度 {latitude} 超出范围 [-90, 90]"
    if longitude < -180 or longitude > 180:
        return False, f"经度 {longitude} 超出范围 [-180, 180]"
    return True, None


def weather_code_to_text(code: int) -> str:
    """
    将WMO天气码转为中文描述

    Args:
        code: WMO天气码

    Returns:
        中文天气描述
    """
    return WEATHER_CODE_MAP.get(code, f"未知天气码({code})")


def format_weather_output(api_response: dict) -> str:
    """
    将API返回的原始JSON格式化为可读的文本

    Args:
        api_response: get_current_weather 的返回值

    Returns:
        格式化后的天气信息字符串
    """
    if not api_response or "current" not in api_response:
        return "无法解析天气数据"

    current = api_response["current"]
    weather_code = current.get("weather_code", -1)
    weather_desc = weather_code_to_text(weather_code)

    lines = [
        "=" * 40,
        "        当前天气报告",
        "=" * 40,
        f" 温度:    {current.get('temperature_2m', 'N/A')}°C",
        f" 湿度:    {current.get('relative_humidity_2m', 'N/A')}%",
        f" 风速:    {current.get('wind_speed_10m', 'N/A')} km/h",
        f" 天气:    {weather_desc}",
        f" 时区:    {api_response.get('timezone', 'N/A')}",
        "=" * 40,
    ]
    return "\n".join(lines)
