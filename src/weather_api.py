"""
天气API调用模块 (实验1 - 服务单元测试)

基于 Open-Meteo 免费天气API (无需API Key)
文档: https://open-meteo.com/en/docs

该模块封装了对远程RESTful微服务的调用，是实验1的测试目标。
"""

import requests
import time
from typing import Optional

# API基础URL
BASE_URL = "https://api.open-meteo.com/v1/forecast"


def _retry_request(func, max_retries=3, backoff=1.5):
    """
    API请求重试装饰器
    应对Open-Meteo免费API的间歇性限流(429)和网络波动
    """
    def wrapper(*args, **kwargs):
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                return func(*args, **kwargs)
            except requests.exceptions.HTTPError as e:
                resp = e.response
                if resp is not None and resp.status_code == 429 and attempt < max_retries:
                    wait = backoff ** attempt
                    print(f"[RETRY] 429限流，{wait:.1f}s后重试 (第{attempt+1}次)...")
                    time.sleep(wait)
                    continue
                last_error = e
                break
            except (requests.exceptions.Timeout,
                    requests.exceptions.ConnectionError) as e:
                if attempt < max_retries:
                    wait = backoff ** attempt
                    print(f"[RETRY] 网络异常，{wait:.1f}s后重试 (第{attempt+1}次)...")
                    time.sleep(wait)
                    continue
                last_error = e
                break
            except requests.exceptions.RequestException as e:
                last_error = e
                break
        # 所有重试都失败
        if last_error:
            print(f"[ERROR] 请求失败(已重试{max_retries}次): {last_error}")
        return None
    return wrapper


def get_current_weather(latitude: float, longitude: float) -> Optional[dict]:
    """
    获取指定经纬度的当前天气数据

    Args:
        latitude:  纬度 (-90 到 90)
        longitude: 经度 (-180 到 180)

    Returns:
        dict: 包含当前温度、风速、湿度等信息的字典
        None: 当API调用失败时返回

    Raises:
        ValueError: 当经纬度超出有效范围时
    """
    if not (-90 <= latitude <= 90):
        raise ValueError(f"纬度 {latitude} 超出有效范围 [-90, 90]")
    if not (-180 <= longitude <= 180):
        raise ValueError(f"经度 {longitude} 超出有效范围 [-180, 180]")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "timezone": "Asia/Shanghai",
    }

    def _do_request():
        response = requests.get(BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    return _retry_request(_do_request)()


def get_weather_forecast(
    latitude: float, longitude: float, forecast_days: int = 3
) -> Optional[dict]:
    """
    获取指定经纬度的天气预报（多日）

    Args:
        latitude:     纬度
        longitude:    经度
        forecast_days: 预报天数 (1-16)

    Returns:
        dict: 包含逐日预报数据的字典
        None: 调用失败时返回
    """
    if not (1 <= forecast_days <= 16):
        raise ValueError(f"预报天数 {forecast_days} 超出范围 [1, 16]")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
        "forecast_days": forecast_days,
        "timezone": "Asia/Shanghai",
    }

    def _do_request():
        response = requests.get(BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    return _retry_request(_do_request)()


def get_air_quality(latitude: float, longitude: float) -> Optional[dict]:
    """
    获取指定经纬度的空气质量数据

    Args:
        latitude:  纬度
        longitude: 经度

    Returns:
        dict: 包含空气质量指标的数据
        None: 调用失败时返回
    """
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "european_aqi,pm10,pm2_5,carbon_monoxide,nitrogen_dioxide",
    }

    def _do_request():
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    return _retry_request(_do_request)()
