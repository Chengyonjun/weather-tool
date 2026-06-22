"""
实验1: 服务单元测试 - 天气API测试用例

测试目标: 对 Open-Meteo RESTful 微服务进行单元测试
使用框架: pytest + requests

质量风险分析:
  1. 网络异常风险 - 超时、断网、DNS解析失败
  2. 参数边界风险 - 经纬度超出范围、预报天数非法
  3. 数据完整性风险 - API返回字段缺失、格式变化
  4. 服务可用性风险 - API服务宕机、限流
"""

import pytest
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from weather_api import get_current_weather, get_weather_forecast, get_air_quality


# ============================================================
# 测试套件1: 参数验证测试（本地逻辑测试）
# ============================================================

class TestParameterValidation:
    """测试参数边界校验逻辑"""

    def test_latitude_out_of_range_positive(self):
        """纬度超过90度应抛出ValueError"""
        with pytest.raises(ValueError, match="超出有效范围"):
            get_current_weather(91.0, 0.0)

    def test_latitude_out_of_range_negative(self):
        """纬度低于-90度应抛出ValueError"""
        with pytest.raises(ValueError, match="超出有效范围"):
            get_current_weather(-91.0, 0.0)

    def test_longitude_out_of_range_positive(self):
        """经度超过180度应抛出ValueError"""
        with pytest.raises(ValueError, match="超出有效范围"):
            get_current_weather(0.0, 181.0)

    def test_longitude_out_of_range_negative(self):
        """经度低于-180度应抛出ValueError"""
        with pytest.raises(ValueError, match="超出有效范围"):
            get_current_weather(0.0, -181.0)

    def test_boundary_value_min_lat(self):
        """边界值: 纬度=-90 (南极) 不抛异常"""
        # 不抛异常即通过
        try:
            get_current_weather(-90.0, 0.0)
        except ValueError:
            pytest.fail("纬度-90是有效边界值，不应抛出异常")

    def test_boundary_value_max_lat(self):
        """边界值: 纬度=90 (北极) 不抛异常"""
        try:
            get_current_weather(90.0, 0.0)
        except ValueError:
            pytest.fail("纬度90是有效边界值，不应抛出异常")

    def test_forecast_days_out_of_range(self):
        """预报天数超出1-16范围应抛出ValueError"""
        with pytest.raises(ValueError, match="超出范围"):
            get_weather_forecast(0.0, 0.0, forecast_days=0)

        with pytest.raises(ValueError, match="超出范围"):
            get_weather_forecast(0.0, 0.0, forecast_days=17)


# ============================================================
# 测试套件2: 真实API调用测试（集成测试）
# ============================================================

class TestRealAPICalls:
    """测试对Open-Meteo真实API的调用"""

    def test_get_current_weather_beijing(self):
        """获取北京(39.9, 116.4)的当前天气"""
        result = get_current_weather(39.9, 116.4)
        assert result is not None, "API应返回有效数据"
        assert "current" in result, "返回数据应包含current字段"
        assert "temperature_2m" in result["current"], "应包含温度数据"

    def test_get_current_weather_nanjing(self):
        """获取南京(32.06, 118.79)的当前天气"""
        result = get_current_weather(32.06, 118.79)
        assert result is not None, "API应返回有效数据"
        assert "current" in result, "返回数据应包含current字段"

    def test_get_current_weather_london(self):
        """获取伦敦(51.5, -0.12)的当前天气 - 测试负经度"""
        result = get_current_weather(51.5, -0.12)
        assert result is not None, "API应返回有效数据"

    def test_get_weather_forecast_3days(self):
        """获取南京3天天气预报"""
        result = get_weather_forecast(32.06, 118.79, forecast_days=3)
        assert result is not None, "API应返回有效数据"
        assert "daily" in result, "返回数据应包含daily字段"
        # 验证预报天数
        daily = result["daily"]
        assert len(daily.get("time", [])) == 3, "应返回3天预报"

    def test_get_weather_forecast_7days(self):
        """获取南京7天天气预报"""
        result = get_weather_forecast(32.06, 118.79, forecast_days=7)
        assert result is not None, "API应返回有效数据"
        daily = result["daily"]
        assert len(daily.get("time", [])) == 7, "应返回7天预报"

    def test_get_air_quality_beijing(self):
        """获取北京空气质量"""
        result = get_air_quality(39.9, 116.4)
        assert result is not None, "API应返回有效数据"


# ============================================================
# 测试套件3: 参数化测试（同一测试逻辑，不同输入）
# ============================================================

# 中国主要城市经纬度
CITY_COORDINATES = [
    ("北京", 39.90, 116.40),
    ("上海", 31.23, 121.47),
    ("南京", 32.06, 118.79),
    ("广州", 23.13, 113.26),
    ("成都", 30.57, 104.06),
    ("哈尔滨", 45.80, 126.53),
    ("拉萨", 29.65, 91.10),
    ("乌鲁木齐", 43.82, 87.61),
]


class TestParameterizedWeather:
    """参数化测试：多城市批量测试"""

    @pytest.mark.parametrize("city_name,lat,lon", CITY_COORDINATES)
    def test_current_weather_multi_city(self, city_name, lat, lon):
        """参数化测试: 批量获取多个中国城市的当前天气"""
        result = get_current_weather(lat, lon)
        assert result is not None, f"{city_name}({lat},{lon}) API调用失败"
        assert "current" in result, f"{city_name} 返回数据缺少current字段"
        assert "temperature_2m" in result["current"], f"{city_name} 缺少温度数据"

        # 温度应在合理范围内 (-80~60°C)
        temp = result["current"]["temperature_2m"]
        assert -80 <= temp <= 60, (
            f"{city_name} 温度 {temp}°C 不合理，应在[-80, 60]范围内"
        )

    @pytest.mark.parametrize(
        "forecast_days", [1, 3, 5, 7, 10, 16]
    )
    def test_forecast_different_days(self, forecast_days):
        """参数化测试: 测试不同预报天数 (1/3/5/7/10/16天)"""
        result = get_weather_forecast(32.06, 118.79, forecast_days=forecast_days)
        assert result is not None, f"{forecast_days}天预报请求失败"
        daily = result["daily"]
        actual_days = len(daily.get("time", []))
        assert actual_days == forecast_days, (
            f"期望 {forecast_days} 天，实际返回 {actual_days} 天"
        )

    @pytest.mark.parametrize(
        "lat,lon,description",
        [
            (0, 0, "赤道与本初子午线交点"),
            (39.9, 116.4, "北京"),
            (51.5, -0.12, "伦敦(负经度)"),
            (-33.87, 151.21, "悉尼(负纬度)"),
            (64.13, -21.93, "雷克雅未克(高纬度)"),
        ],
    )
    def test_special_coordinates(self, lat, lon, description):
        """参数化测试: 测试特殊地理坐标"""
        result = get_current_weather(lat, lon)
        assert result is not None, f"{description} API调用失败"
        assert "current" in result, f"{description} 缺少current字段"


# ============================================================
# 测试套件4: 响应结构验证
# ============================================================

class TestResponseStructure:
    """验证API返回数据的结构完整性"""

    def test_current_weather_response_structure(self):
        """检查当前天气响应的必要字段"""
        result = get_current_weather(39.9, 116.4)
        assert "latitude" in result
        assert "longitude" in result
        assert "timezone" in result
        assert "current_units" in result  # 单位信息
        assert "current" in result

        current = result["current"]
        required_fields = [
            "temperature_2m",
            "relative_humidity_2m",
            "wind_speed_10m",
            "weather_code",
        ]
        for field in required_fields:
            assert field in current, f"缺少必要字段: {field}"

    def test_forecast_response_structure(self):
        """检查预报响应的必要字段"""
        result = get_weather_forecast(32.06, 118.79)
        assert "daily" in result
        daily = result["daily"]
        required_fields = [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "weather_code",
        ]
        for field in required_fields:
            assert field in daily, f"缺少必要字段: {field}"
