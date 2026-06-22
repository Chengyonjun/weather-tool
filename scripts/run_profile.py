"""
=============================================================================
  实验3: 程序性能跟踪 (Performance Profiling)
=============================================================================

本脚本对 data_processor.py 中的函数进行 CPU 和内存性能分析。

运行方式:
  1. CPU分析:  python scripts/profile.py --mode cpu
  2. 内存分析:  python scripts/profile.py --mode memory
  3. 全部分析:  python scripts/profile.py --mode all

输出:
  - 终端打印性能报告
  - 生成 profile_results.txt 文件
=============================================================================
"""

import argparse
import cProfile
import pstats
import io
import sys
import os
import time
from pathlib import Path

# 添加项目根目录
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from data_processor import (
    convert_temperatures,
    calculate_statistics,
    generate_mock_weather_history,
    aggregate_weather_data,
)


def create_large_dataset():
    """创建大规模测试数据集"""
    print("[INFO] 生成大规模测试数据 (100城市 × 365天 = 36500条记录)...")
    return generate_mock_weather_history(city_count=100, days=365)


def run_cpu_intensive_work():
    """
    模拟CPU密集型工作负载
    包含大量循环计算、统计分析和数据转换
    """
    print("=" * 60)
    print("  CPU 性能分析 - 开始")
    print("=" * 60)

    # 1. 生成大数据集
    records = create_large_dataset()
    print(f"  [1/4] 数据生成完成: {len(records)} 条记录")

    # 2. 数据聚合 (大量循环和哈希操作)
    start = time.perf_counter()
    aggregated = aggregate_weather_data(records)
    elapsed = time.perf_counter() - start
    print(f"  [2/4] 数据聚合完成: {len(aggregated)} 个城市, 耗时 {elapsed:.3f}s")

    # 3. 统计计算 (数学运算密集型)
    all_temps = [float(r["temperature"]) for r in records]
    start = time.perf_counter()
    stats = calculate_statistics(all_temps)
    elapsed = time.perf_counter() - start
    print(f"  [3/4] 统计计算完成, 耗时 {elapsed:.3f}s")
    print(f"       均值={stats['mean']}°C, 中位数={stats['median']}°C")
    print(f"       标准差={stats['std_dev']}°C, 范围=[{stats['min']}, {stats['max']}]")

    # 4. 温度转换 (浮点运算密集型)
    start = time.perf_counter()
    temps_f = convert_temperatures(all_temps, "fahrenheit")
    temps_k = convert_temperatures(all_temps, "kelvin")
    elapsed = time.perf_counter() - start
    print(f"  [4/4] 温度转换完成 ({len(all_temps)}个数据), 耗时 {elapsed:.3f}s")

    print("=" * 60)
    return records, aggregated, stats


def run_memory_analysis():
    """
    内存性能分析
    使用 memory_profiler 检查内存分配情况
    """
    print("=" * 60)
    print("  内存性能分析 - 开始")
    print("=" * 60)

    try:
        from memory_profiler import memory_usage
    except ImportError:
        print("[ERROR] 请先安装 memory_profiler: pip install memory-profiler")
        print("[INFO]  改用内置方法粗略分析...")
        return _fallback_memory_analysis()

    print("\n[1/3] 分析数据生成阶段的内存使用...")
    mem_before = memory_usage(-1, interval=0.1, timeout=1)[0]
    mem_usage_gen = memory_usage(
        (generate_mock_weather_history, (200, 365)), interval=0.1
    )
    peak_gen = max(mem_usage_gen)
    print(f"  生成阶段内存峰值: {peak_gen:.1f} MiB (基线: {mem_before:.1f} MiB)")

    records = generate_mock_weather_history(200, 365)

    print("\n[2/3] 分析数据聚合阶段的内存使用...")
    mem_usage_agg = memory_usage(
        (aggregate_weather_data, (records,)), interval=0.1
    )
    peak_agg = max(mem_usage_agg)
    print(f"  聚合阶段内存峰值: {peak_agg:.1f} MiB")

    print("\n[3/3] 分析大数据集常驻内存...")
    # 检查内存占用级别
    import sys as _sys
    records_size = _sys.getsizeof(records)
    # 更准确的大小估算
    approx_size_mb = len(records) * 300 / (1024 * 1024)  # 每条记录约300字节
    print(f"  记录列表近似大小: {approx_size_mb:.1f} MiB")
    print(f"  记录数量: {len(records)}")

    print("=" * 60)


def _fallback_memory_analysis():
    """备用内存分析(不依赖memory_profiler)"""
    import sys as _sys

    print("\n[1/3] 小规模数据内存占用...")
    small = generate_mock_weather_history(10, 30)
    small_size = _sys.getsizeof(small)
    print(f"  300条记录: {small_size} bytes (sys.getsizeof)")

    print("\n[2/3] 中规模数据内存占用...")
    medium = generate_mock_weather_history(50, 100)
    medium_size = _sys.getsizeof(medium)
    print(f"  5000条记录: {medium_size} bytes (sys.getsizeof)")

    print("\n[3/3] 大规模数据内存占用...")
    large = generate_mock_weather_history(100, 365)
    large_size = _sys.getsizeof(large)
    print(f"  36500条记录: {large_size} bytes (sys.getsizeof)")
    print(f"  近似每记录: {large_size / 36500:.0f} bytes (list overhead)")

    # 估算实际内存 (含dict开销)
    est_per_record = 280  # bytes per dict estimate
    print(f"\n  估算实际内存占用: ~{36500 * est_per_record / (1024*1024):.1f} MiB")

    print("=" * 60)


def profile_cpu(output_file: str):
    """
    使用 cProfile 进行CPU性能剖析
    """
    print("\n[PROFILE] 启动 cProfile CPU分析...\n")

    profiler = cProfile.Profile()
    profiler.enable()

    # 运行所有CPU密集任务
    run_cpu_intensive_work()

    profiler.disable()

    # 生成报告
    s = io.StringIO()
    ps = pstats.Stats(profiler, stream=s)

    # 按累计时间排序 (显示前20)
    ps.sort_stats("cumtime")
    s.write("\n" + "=" * 70 + "\n")
    s.write("  CPU Profile: 按累计时间排序 (Top 20)\n")
    s.write("=" * 70 + "\n")
    ps.print_stats(20)

    # 按自身时间排序 (显示前20) - 定位真正的瓶颈
    ps.sort_stats("tottime")
    s.write("\n" + "=" * 70 + "\n")
    s.write("  CPU Profile: 按自身时间排序 (Top 20) - 定位瓶颈\n")
    s.write("=" * 70 + "\n")
    ps.print_stats(20)

    # 按调用次数排序
    ps.sort_stats("ncalls")
    s.write("\n" + "=" * 70 + "\n")
    s.write("  CPU Profile: 按调用次数排序 (Top 10)\n")
    s.write("=" * 70 + "\n")
    ps.print_stats(10)

    report = s.getvalue()
    print(report)

    # 写入文件
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n[DONE] CPU性能报告已保存到: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="天气工具性能分析")
    parser.add_argument(
        "--mode",
        choices=["cpu", "memory", "all"],
        default="all",
        help="分析模式: cpu, memory, all (默认: all)",
    )
    args = parser.parse_args()

    output_dir = Path(__file__).parent.parent / "results"
    output_dir.mkdir(exist_ok=True)

    print("\n" + "█" * 60)
    print("  实验3: 程序性能跟踪 (Performance Profiling)")
    print("  目标: 天气数据查询工具")
    print("█" * 60)

    if args.mode in ("cpu", "all"):
        profile_cpu(str(output_dir / "cpu_profile.txt"))

    if args.mode in ("memory", "all"):
        print("\n")
        run_memory_analysis()

    # 总结
    if args.mode == "all":
        print("\n" + "█" * 60)
        print("  性能分析完成!")
        print(f"  报告保存在: {output_dir}")
        print("█" * 60)


if __name__ == "__main__":
    main()
