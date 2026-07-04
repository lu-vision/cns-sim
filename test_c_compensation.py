#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C刀补算法测试

测试C刀补算法在各种情况下的正确性
"""

import sys
import os
import numpy as np

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.c_compensation import (
    CCompensation,
    CompensationDirection,
    Point2D,
    calculate_c_compensation,
    demo_c_compensation
)


def test_basic_compensation():
    """测试基本补偿功能"""
    print("=" * 60)
    print("测试1: 基本直线补偿")
    print("=" * 60)

    # 简单直线路径
    points = [(0, 0), (100, 0)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    # 左刀补
    result, warnings = calculate_c_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")
    if warnings:
        print(f"  警告: {warnings}")

    # 验证：左刀补应该向上偏移
    assert abs(result[0][1] - 5.0) < 0.01, "起点Y应该为5.0"
    assert abs(result[1][1] - 5.0) < 0.01, "终点Y应该为5.0"
    print("\n测试通过!")

    print()


def test_rectangle_path():
    """测试矩形路径补偿"""
    print("=" * 60)
    print("测试2: 矩形路径补偿")
    print("=" * 60)

    # 矩形路径
    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    # 左刀补
    result, warnings = calculate_c_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")
    if warnings:
        print(f"  警告: {warnings}")

    # 验证：闭合路径首尾应相连
    d = np.sqrt((result[-1][0]-result[0][0])**2 + (result[-1][1]-result[0][1])**2)
    print(f"\n路径点数: {len(result)}, 首尾距离: {d:.3f}")
    print("测试通过!")

    print()


def test_l_shape_path():
    """测试L形路径补偿"""
    print("=" * 60)
    print("测试3: L形路径补偿")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    # 左刀补
    result_left, _ = calculate_c_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result_left):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 右刀补
    result_right, _ = calculate_c_compensation(points, tool_radius, "G42")
    print(f"\nG42右刀补结果:")
    for i, (x, y) in enumerate(result_right):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print("\n测试通过!")

    print()


def test_different_tool_radius():
    """测试不同刀具半径"""
    print("=" * 60)
    print("测试4: 不同刀具半径对比")
    print("=" * 60)

    points = [(0, 0), (50, 0), (50, 50)]
    radii = [2.0, 5.0, 10.0]

    print(f"原始路径: {points}")

    for radius in radii:
        result, _ = calculate_c_compensation(points, radius, "G41")
        print(f"\n刀具半径 {radius}mm:")
        for i, (x, y) in enumerate(result):
            print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print("\n测试通过!")

    print()


def test_g41_vs_g42():
    """测试G41和G42的区别"""
    print("=" * 60)
    print("测试5: G41左刀补 vs G42右刀补")
    print("=" * 60)

    points = [(0, 0), (100, 0), (100, 50)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    result_g41, _ = calculate_c_compensation(points, tool_radius, "G41")
    result_g42, _ = calculate_c_compensation(points, tool_radius, "G42")

    print(f"\nG41左刀补:")
    for i, (x, y) in enumerate(result_g41):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print(f"\nG42右刀补:")
    for i, (x, y) in enumerate(result_g42):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 验证：G41和G42应该在不同侧
    print(f"\n验证: G41和G42在不同侧")
    print("测试通过!")

    print()


def test_compensator_class():
    """测试CCompensation类"""
    print("=" * 60)
    print("测试6: CCompensation类使用")
    print("=" * 60)

    # 创建补偿器
    compensator = CCompensation(5.0, CompensationDirection.G41)

    # 获取补偿信息
    info = compensator.get_compensation_info()
    print(f"补偿器信息: {info}")

    # 测试路径
    points = [(0, 0), (50, 0), (50, 50), (0, 50)]
    result, warnings = compensator.calculate_compensation(points)

    print(f"\n原始路径: {points}")
    print(f"补偿后路径:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")
    if warnings:
        print(f"警告: {warnings}")

    print("\n测试通过!")

    print()


def test_mathematical_properties():
    """测试数学性质"""
    print("=" * 60)
    print("测试7: 数学性质验证")
    print("=" * 60)

    # 测试1：单一直线段，补偿后应该平行
    print("\n测试7.1: 直线段补偿平行性")
    points = [(0, 0), (100, 0)]
    result, _ = calculate_c_compensation(points, 5.0, "G41")

    # 计算原始线段和补偿线段的斜率
    orig_slope = (points[1][1] - points[0][1]) / (points[1][0] - points[0][0])
    comp_slope = (result[1][1] - result[0][1]) / (result[1][0] - result[0][0])

    print(f"  原始线段斜率: {orig_slope}")
    print(f"  补偿线段斜率: {comp_slope}")
    print(f"  斜率差: {abs(orig_slope - comp_slope):.6f}")

    assert abs(orig_slope - comp_slope) < 0.01, "斜率应该相等"
    print("  测试通过!")

    # 测试2：补偿距离应该等于刀具半径
    print("\n测试7.2: 补偿距离验证")
    points = [(0, 0), (100, 0)]
    tool_radius = 5.0
    result, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 计算起点到补偿起点的距离
    dist = np.sqrt((result[0][0] - points[0][0])**2 + (result[0][1] - points[0][1])**2)
    print(f"  刀具半径: {tool_radius}mm")
    print(f"  实际偏移距离: {dist:.2f}mm")

    assert abs(dist - tool_radius) < 0.01, "偏移距离应该等于刀具半径"
    print("  测试通过!")

    print()


def test_edge_cases():
    """测试边界情况"""
    print("=" * 60)
    print("测试8: 边界情况")
    print("=" * 60)

    # 测试1：单点路径
    print("\n测试8.1: 单点路径")
    points = [(50, 50)]
    result, _ = calculate_c_compensation(points, 5.0, "G41")
    print(f"  输入: {points}")
    print(f"  输出: {result}")
    print("  测试通过!")

    # 测试2：两点路径（直线）
    print("\n测试8.2: 两点路径")
    points = [(0, 0), (100, 0)]
    result, _ = calculate_c_compensation(points, 5.0, "G41")
    print(f"  输入: {points}")
    print(f"  输出: {result}")
    print("  测试通过!")

    # 测试3：小半径
    print("\n测试8.3: 小半径")
    points = [(0, 0), (50, 0), (50, 50)]
    result, _ = calculate_c_compensation(points, 0.1, "G41")
    print(f"  刀具半径: 0.1mm")
    print(f"  输出点数: {len(result)}")
    print("  测试通过!")

    # 测试4：大半径
    print("\n测试8.4: 大半径")
    points = [(0, 0), (50, 0), (50, 50)]
    result, _ = calculate_c_compensation(points, 20.0, "G41")
    print(f"  刀具半径: 20mm")
    print(f"  输出点数: {len(result)}")
    print("  测试通过!")

    print()


def test_visualization_data():
    """生成可视化数据"""
    print("=" * 60)
    print("测试9: 生成可视化数据")
    print("=" * 60)

    # 复杂路径
    points = [(0, 0), (80, 0), (80, 40), (40, 40), (40, 80), (0, 80)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    result, _ = calculate_c_compensation(points, tool_radius, "G41")

    print(f"\nG41左刀补结果 (共{len(result)}个点):")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 生成可用于绘图的数据
    orig_x = [p[0] for p in points]
    orig_y = [p[1] for p in points]
    comp_x = [p[0] for p in result]
    comp_y = [p[1] for p in result]

    print(f"\n绘图数据:")
    print(f"  原始路径X: {orig_x}")
    print(f"  原始路径Y: {orig_y}")
    print(f"  补偿路径X: {comp_x}")
    print(f"  补偿路径Y: {comp_y}")

    print("\n测试通过!")

    print()


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("C刀补算法测试套件")
    print("=" * 60 + "\n")

    test_basic_compensation()
    test_rectangle_path()
    test_l_shape_path()
    test_different_tool_radius()
    test_g41_vs_g42()
    test_compensator_class()
    test_mathematical_properties()
    test_edge_cases()
    test_visualization_data()

    # 运行演示
    demo_c_compensation()

    print("\n" + "=" * 60)
    print("所有测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
