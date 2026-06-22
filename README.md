# Weather Data Query Tool - 天气数据查询工具

软件测试综合实验项目 (实验1/2/3)

## 项目结构

```
weather-tool/
├── src/
│   ├── weather_api.py       # 天气API调用 (实验1: 服务单元测试)
│   ├── data_processor.py    # 数据处理 (实验3: 性能跟踪)
│   └── utils.py             # 工具函数
├── tests/
│   ├── test_weather_api.py  # API测试用例 (实验1)
│   ├── test_data_processor.py # 数据处理测试
│   └── test_utils.py        # 工具函数测试
├── scripts/
│   └── run_profile.py       # 性能分析脚本 (实验3)
├── .github/workflows/
│   └── ci.yml               # CI配置 (实验2)
└── requirements.txt
```

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行所有测试
pytest tests/ -v

# 3. 运行性能分析
python scripts/run_profile.py --mode all
```

## 实验对照

| 实验 | 文件 | 说明 |
|------|------|------|
| 实验1: 服务单元测试 | `tests/test_weather_api.py` | 对Open-Meteo REST API的pytest测试 |
| 实验2: 持续集成测试 | `.github/workflows/ci.yml` | GitHub Actions自动测试 |
| 实验3: 程序性能跟踪 | `scripts/profile.py` | cProfile + memory_profiler分析 |
