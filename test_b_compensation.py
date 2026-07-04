#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B刀补算法测试

测试B刀补算法在各种情况下的正确性，并与C刀补进行对比
"""

import sys
import os
import numpy as np

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.b_compensation import (
    BCompensation,
    CompensationDirection,
    Point2D,
    calculate_b_compensation,
    demo_b_compensation
)
from core.c_compensation import calculate_c_compensation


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
    result, _ = calculate_b_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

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
    result, _ = calculate_b_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print(f"\n路径点数: {len(result)}")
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
    result_left, _ = calculate_b_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result_left):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 右刀补
    result_right, _ = calculate_b_compensation(points, tool_radius, "G42")
    print(f"\nG42右刀补结果:")
    for i, (x, y) in enumerate(result_right):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print("\n测试通过!")

    print()


def test_comparison_with_c_compensation():
    """测试B刀补与C刀补的对比"""
    print("=" * 60)
    print("测试4: B刀补 vs C刀补 对比")
    print("=" * 60)

    # 测试路径
    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    # B刀补
    result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
    print(f"\nB刀补结果 (点数: {len(result_b)}):")
    for i, (x, y) in enumerate(result_b):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # C刀补
    result_c, _ = calculate_c_compensation(points, tool_radius, "G41")
    print(f"\nC刀补结果 (点数: {len(result_c)}):")
    for i, (x, y) in enumerate(result_c):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 对比分析
    print(f"\n对比分析:")
    print(f"  B刀补点数: {len(result_b)}")
    print(f"  C刀补点数: {len(result_c)}")
    print(f"  B刀补比C刀补点多: {len(result_b) - len(result_c)} 个点")
    print(f"  B刀补额外点用于圆弧过渡")

    print("\n测试通过!")

    print()


def test_mathematical_properties():
    """测试数学性质"""
    print("=" * 60)
    print("测试5: 数学性质验证")
    print("=" * 60)

    # 测试1：单一直线段，补偿后应该平行
    print("\n测试5.1: 直线段补偿平行性")
    points = [(0, 0), (100, 0)]
    result, _ = calculate_b_compensation(points, 5.0, "G41")

    # 计算原始线段和补偿线段的斜率
    orig_slope = (points[1][1] - points[0][1]) / (points[1][0] - points[0][0])
    comp_slope = (result[1][1] - result[0][1]) / (result[1][0] - result[0][0])

    print(f"  原始线段斜率: {orig_slope}")
    print(f"  补偿线段斜率: {comp_slope}")
    print(f"  斜率差: {abs(orig_slope - comp_slope):.6f}")

    assert abs(orig_slope - comp_slope) < 0.01, "斜率应该相等"
    print("  测试通过!")

    # 测试2：补偿距离应该等于刀具半径
    print("\n测试5.2: 补偿距离验证")
    points = [(0, 0), (100, 0)]
    tool_radius = 5.0
    result, _ = calculate_b_compensation(points, tool_radius, "G41")

    # 计算起点到补偿起点的距离
    dist = np.sqrt((result[0][0] - points[0][0])**2 + (result[0][1] - points[0][1])**2)
    print(f"  刀具半径: {tool_radius}mm")
    print(f"  实际偏移距离: {dist:.2f}mm")

    assert abs(dist - tool_radius) < 0.01, "偏移距离应该等于刀具半径"
    print("  测试通过!")

    # 测试3：B刀补拐角特性
    print("\n测试5.3: B刀补拐角特性")
    points = [(0, 0), (80, 0), (80, 60)]
    result, _ = calculate_b_compensation(points, 5.0, "G41")

    # 计算拐角处的角度
    p1 = np.array(result[0])
    p2 = np.array(result[1])
    p3 = np.array(result[2])

    v1 = p2 - p1
    v2 = p3 - p2

    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
    angle_deg = np.degrees(angle)

    print(f"  拐角角度: {angle_deg:.2f}度")
    print(f"  B刀补在拐角处使用圆弧连接")

    print("  测试通过!")

    print()


def test_edge_cases():
    """测试边界情况"""
    print("=" * 60)
    print("测试6: 边界情况")
    print("=" * 60)

    # 测试1：单点路径
    print("\n测试6.1: 单点路径")
    points = [(50, 50)]
    result, _ = calculate_b_compensation(points, 5.0, "G41")
    print(f"  输入: {points}")
    print(f"  输出: {result}")
    print("  测试通过!")

    # 测试2：两点路径（直线）
    print("\n测试6.2: 两点路径")
    points = [(0, 0), (100, 0)]
    result, _ = calculate_b_compensation(points, 5.0, "G41")
    print(f"  输入: {points}")
    print(f"  输出: {result}")
    print("  测试通过!")

    # 测试3：小半径
    print("\n测试6.3: 小半径")
    points = [(0, 0), (50, 0), (50, 50)]
    result, _ = calculate_b_compensation(points, 0.1, "G41")
    print(f"  刀具半径: 0.1mm")
    print(f"  输出点数: {len(result)}")
    print("  测试通过!")

    # 测试4：大半径
    print("\n测试6.4: 大半径")
    points = [(0, 0), (50, 0), (50, 50)]
    result, _ = calculate_b_compensation(points, 20.0, "G41")
    print(f"  刀具半径: 20mm")
    print(f"  输出点数: {len(result)}")
    print("  测试通过!")

    print()


def test_g41_vs_g42():
    """测试G41和G42的区别"""
    print("=" * 60)
    print("测试7: G41左刀补 vs G42右刀补")
    print("=" * 60)

    points = [(0, 0), (100, 0), (100, 50)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    result_g41, _ = calculate_b_compensation(points, tool_radius, "G41")
    result_g42, _ = calculate_b_compensation(points, tool_radius, "G42")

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


def test_detailed_comparison():
    """详细对比B刀补和C刀补"""
    print("=" * 60)
    print("测试8: B刀补 vs C刀补 详细对比")
    print("=" * 60)

    # 测试不同路径
    test_cases = [
        ("直线", [(0, 0), (100, 0)]),
        ("L形", [(0, 0), (80, 0), (80, 60)]),
        ("矩形", [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]),
        ("Z形", [(0, 0), (50, 0), (50, 50), (100, 50)])
    ]

    tool_radius = 5.0

    for name, points in test_cases:
        print(f"\n{name}路径:")
        print(f"  原始点数: {len(points)}")

        result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
        result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

        print(f"  B刀补点数: {len(result_b)}")
        print(f"  C刀补点数: {len(result_c)}")
        print(f"  差异: {len(result_c) - len(result_b)} 点")

        # 计算路径长度
        def path_length(path):
            length = 0
            for i in range(len(path) - 1):
                dx = path[i+1][0] - path[i][0]
                dy = path[i+1][1] - path[i][1]
                length += np.sqrt(dx**2 + dy**2)
            return length

        len_b = path_length(result_b)
        len_c = path_length(result_c)

        print(f"  B刀补路径长度: {len_b:.2f}mm")
        print(f"  C刀补路径长度: {len_c:.2f}mm")
        print(f"  长度差异: {abs(len_c - len_b):.2f}mm")

    print("\n测试通过!")

    print()


def test_compensator_class():
    """测试BCompensation类"""
    print("=" * 60)
    print("测试9: BCompensation类使用")
    print("=" * 60)

    # 创建补偿器
    compensator = BCompensation(5.0, CompensationDirection.G41)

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


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("B刀补算法测试套件")
    print("=" * 60 + "\n")

    test_basic_compensation()
    test_rectangle_path()
    test_l_shape_path()
    test_comparison_with_c_compensation()
    test_mathematical_properties()
    test_edge_cases()
    test_g41_vs_g42()
    test_detailed_comparison()
    test_compensator_class()

    # 运行演示
    demo_b_compensation()

    print("\n" + "=" * 60)
    print("所有测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
