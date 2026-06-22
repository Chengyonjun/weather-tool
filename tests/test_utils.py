"""
工具函数模块单元测试

测试坐标验证、天气码转换、输出格式化功能。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from utils import (
    validate_coordinates,
    weather_code_to_text,
    format_weather_output,
)


class TestValidateCoordinates:
    """坐标验证测试"""

    @pytest.mark.parametrize(
        "lat,lon,expected",
        [
            (0, 0, True),           # 赤道/本初子午线
            (90, 180, True),        # 边界最大值
            (-90, -180, True),      # 边界最小值
            (32.06, 118.79, True),  # 南京
            (39.9, 116.4, True),    # 北京
            (-33.87, 151.21, True), # 悉尼
        ],
    )
    def test_valid_coordinates(self, lat, lon, expected):
        """合法坐标应通过验证"""
        valid, error = validate_coordinates(lat, lon)
        assert valid == expected, f"坐标({lat},{lon})应该合法，错误: {error}"

    @pytest.mark.parametrize(
        "lat,lon,expected_msg",
        [
            (91, 0, "纬度"),
            (-91, 0, "纬度"),
            (0, 181, "经度"),
            (0, -181, "经度"),
        ],
    )
    def test_invalid_coordinates(self, lat, lon, expected_msg):
        """非法坐标应返回错误信息"""
        valid, error = validate_coordinates(lat, lon)
        assert not valid
        assert expected_msg in error

    def test_non_numeric_latitude(self):
        """非数值纬度应报错"""
        valid, error = validate_coordinates("abc", 0)
        assert not valid
        assert "数值类型" in error

    def test_non_numeric_longitude(self):
        """非数值经度应报错"""
        valid, error = validate_coordinates(0, None)
        assert not valid
        assert "数值类型" in error


class TestWeatherCodeToText:
    """天气码转换测试"""

    def test_known_code_sunny(self):
        """已知码: 晴天"""
        assert weather_code_to_text(0) == "晴天"

    def test_known_code_rain(self):
        """已知码: 中雨"""
        assert weather_code_to_text(63) == "中雨"

    def test_known_code_thunderstorm(self):
        """已知码: 雷暴"""
        assert weather_code_to_text(95) == "雷暴"

    def test_unknown_code(self):
        """未知码返回提示信息"""
        result = weather_code_to_text(999)
        assert "未知天气码" in result
        assert "999" in result


class TestFormatWeatherOutput:
    """输出格式化测试"""

    def test_format_valid_response(self):
        """有效API响应应正确格式化"""
        mock_response = {
            "latitude": 32.06,
            "longitude": 118.79,
            "timezone": "Asia/Shanghai",
            "current": {
                "temperature_2m": 25.3,
                "relative_humidity_2m": 65,
                "wind_speed_10m": 12.5,
                "weather_code": 0,
            },
        }
        output = format_weather_output(mock_response)
        assert "当前天气报告" in output
        assert "25.3" in output
        assert "65" in output
        assert "12.5" in output
        assert "晴天" in output

    def test_format_empty_response(self):
        """空响应返回错误提示"""
        output = format_weather_output({})
        assert "无法解析" in output

    def test_format_none_response(self):
        """None响应返回错误提示"""
        output = format_weather_output(None)
        assert "无法解析" in output
