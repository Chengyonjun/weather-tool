"""
数据处理模块 (实验3 - 程序性能跟踪)

该模块包含CPU密集型和内存密集型的函数，
用于性能剖析实验的分析目标。
"""

import math
import random
from typing import List, Dict, Tuple


def convert_temperatures(
    temps_celsius: List[float], to_unit: str = "fahrenheit"
) -> List[float]:
    """
    批量温度转换 (CPU密集型)
    对大量温度数据进行反复转换计算

    Args:
        temps_celsius: 摄氏度温度列表
        to_unit: 目标单位 'fahrenheit' 或 'kelvin'

    Returns:
        转换后的温度列表
    """
    result = []
    for temp in temps_celsius:
        if to_unit == "fahrenheit":
            # 华氏度 = 摄氏度 × 9/5 + 32
            converted = temp * 9.0 / 5.0 + 32.0
        elif to_unit == "kelvin":
            # 开尔文 = 摄氏度 + 273.15
            converted = temp + 273.15
        else:
            raise ValueError(f"不支持的温度单位: {to_unit}")
        result.append(round(converted, 2))
    return result


def calculate_statistics(data: List[float]) -> Dict[str, float]:
    """
    计算数据的统计指标 (CPU密集型)
    包含均值、中位数、标准差、最大最小值等

    Args:
        data: 数值列表

    Returns:
        包含各项统计指标的字典
    """
    if not data:
        return {"count": 0}

    n = len(data)
    mean = sum(data) / n

    # 计算中位数
    sorted_data = sorted(data)
    if n % 2 == 0:
        median = (sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2.0
    else:
        median = sorted_data[n // 2]

    # 计算标准差
    variance = sum((x - mean) ** 2 for x in data) / n
    std_dev = math.sqrt(variance)

    return {
        "count": n,
        "mean": round(mean, 2),
        "median": round(median, 2),
        "std_dev": round(std_dev, 2),
        "min": round(min(data), 2),
        "max": round(max(data), 2),
        "range": round(max(data) - min(data), 2),
    }


def generate_mock_weather_history(
    city_count: int, days: int
) -> List[Dict[str, object]]:
    """
    生成模拟的历史天气数据 (内存密集型)
    用于测试大数据量下程序的内存表现

    Args:
        city_count: 城市数量
        days: 每个城市的天数

    Returns:
        包含大量天气记录的列表
    """
    cities = [f"City_{i}" for i in range(city_count)]
    records = []

    for city in cities:
        base_temp = random.uniform(5.0, 35.0)
        for day in range(days):
            record = {
                "city": city,
                "day": day + 1,
                "temperature": round(base_temp + random.uniform(-10, 10), 2),
                "humidity": round(random.uniform(30, 95), 1),
                "pressure": round(random.uniform(990, 1030), 1),
                "wind_speed": round(random.uniform(0, 30), 1),
                "precipitation": round(random.uniform(0, 50), 2),
                "uv_index": round(random.uniform(0, 11), 1),
            }
            records.append(record)

    return records


def aggregate_weather_data(
    records: List[Dict[str, object]]
) -> Dict[str, Dict[str, float]]:
    """
    聚合天气数据 (CPU + 内存密集型)
    按城市分组计算平均温度、最高温度、最低温度等

    Args:
        records: generate_mock_weather_history 生成的记录列表

    Returns:
        按城市聚合后的统计结果
    """
    city_data: Dict[str, List[float]] = {}
    city_humidity: Dict[str, List[float]] = {}
    city_wind: Dict[str, List[float]] = {}

    # 按城市分组
    for record in records:
        city = str(record["city"])
        if city not in city_data:
            city_data[city] = []
            city_humidity[city] = []
            city_wind[city] = []
        city_data[city].append(float(record["temperature"]))
        city_humidity[city].append(float(record["humidity"]))
        city_wind[city].append(float(record["wind_speed"]))

    # 计算每个城市的统计值
    result = {}
    for city in city_data:
        temps = city_data[city]
        hums = city_humidity[city]
        winds = city_wind[city]

        result[city] = {
            "avg_temp": round(sum(temps) / len(temps), 2),
            "max_temp": round(max(temps), 2),
            "min_temp": round(min(temps), 2),
            "avg_humidity": round(sum(hums) / len(hums), 1),
            "avg_wind": round(sum(winds) / len(winds), 1),
        }

    return result
