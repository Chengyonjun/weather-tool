"""
数据处理模块单元测试

测试 data_processor.py 中的温度转换、统计计算、
数据生成和数据聚合功能。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from data_processor import (
    convert_temperatures,
    calculate_statistics,
    generate_mock_weather_history,
    aggregate_weather_data,
)


class TestConvertTemperatures:
    """温度转换测试"""

    def test_celsius_to_fahrenheit(self):
        """摄氏度转华氏度"""
        result = convert_temperatures([0, 100], "fahrenheit")
        assert result == [32.0, 212.0]

    def test_celsius_to_kelvin(self):
        """摄氏度转开尔文"""
        result = convert_temperatures([0, 100], "kelvin")
        assert result == [273.15, 373.15]

    def test_negative_temperature(self):
        """负温度转换"""
        result = convert_temperatures([-40], "fahrenheit")
        assert result == [-40.0]  # -40°C = -40°F

    def test_empty_list(self):
        """空列表应返回空列表"""
        result = convert_temperatures([], "fahrenheit")
        assert result == []

    def test_invalid_unit(self):
        """不支持的单位应抛出ValueError"""
        with pytest.raises(ValueError, match="不支持的温度单位"):
            convert_temperatures([25.0], "rankine")


class TestCalculateStatistics:
    """统计计算测试"""

    def test_basic_stats(self):
        """基本统计计算"""
        data = [10, 20, 30, 40, 50]
        stats = calculate_statistics(data)
        assert stats["count"] == 5
        assert stats["mean"] == 30.0
        assert stats["median"] == 30.0
        assert stats["min"] == 10.0
        assert stats["max"] == 50.0

    def test_even_count_median(self):
        """偶数个数据的中位数"""
        data = [10, 20, 30, 40]
        stats = calculate_statistics(data)
        assert stats["median"] == 25.0  # (20+30)/2

    def test_std_dev(self):
        """标准差计算验证"""
        data = [2, 4, 4, 4, 5, 5, 7, 9]
        stats = calculate_statistics(data)
        # 理论标准差约为2.0
        assert 1.9 <= stats["std_dev"] <= 2.1

    def test_single_value(self):
        """单个值的统计"""
        data = [42.0]
        stats = calculate_statistics(data)
        assert stats["count"] == 1
        assert stats["mean"] == 42.0
        assert stats["std_dev"] == 0.0

    def test_empty_data(self):
        """空数据返回count=0"""
        stats = calculate_statistics([])
        assert stats["count"] == 0


class TestGenerateMockData:
    """模拟数据生成测试"""

    def test_record_count(self):
        """生成的数据条数正确"""
        city_count, days = 5, 30
        records = generate_mock_weather_history(city_count, days)
        assert len(records) == city_count * days

    def test_record_structure(self):
        """每条记录包含所有必要字段"""
        records = generate_mock_weather_history(2, 3)
        record = records[0]
        required_fields = [
            "city", "day", "temperature", "humidity",
            "pressure", "wind_speed", "precipitation", "uv_index",
        ]
        for field in required_fields:
            assert field in record, f"缺少字段: {field}"

    def test_temperature_range(self):
        """生成温度在合理范围内"""
        records = generate_mock_weather_history(10, 100)
        for r in records:
            assert -15 <= r["temperature"] <= 55, f"温度 {r['temperature']} 不合理"


class TestAggregateWeatherData:
    """数据聚合测试"""

    def test_aggregation_correctness(self):
        """验证聚合计算的正确性"""
        # 构造已知数据
        records = [
            {"city": "TestCity", "day": 1, "temperature": 20.0, "humidity": 50.0, "wind_speed": 10.0},
            {"city": "TestCity", "day": 2, "temperature": 30.0, "humidity": 60.0, "wind_speed": 20.0},
        ]
        result = aggregate_weather_data(records)
        assert "TestCity" in result
        city_stats = result["TestCity"]
        assert city_stats["avg_temp"] == 25.0
        assert city_stats["max_temp"] == 30.0
        assert city_stats["min_temp"] == 20.0
        assert city_stats["avg_humidity"] == 55.0
        assert city_stats["avg_wind"] == 15.0

    def test_empty_records(self):
        """空记录返回空字典"""
        result = aggregate_weather_data([])
        assert result == {}

    def test_multi_city_separation(self):
        """多城市数据正确分离"""
        records = [
            {"city": "A", "day": 1, "temperature": 10, "humidity": 40, "wind_speed": 5},
            {"city": "B", "day": 1, "temperature": 20, "humidity": 50, "wind_speed": 10},
            {"city": "A", "day": 2, "temperature": 30, "humidity": 60, "wind_speed": 15},
        ]
        result = aggregate_weather_data(records)
        assert len(result) == 2
        assert "A" in result and "B" in result
