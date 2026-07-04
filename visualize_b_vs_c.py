#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B刀补 vs C刀补 可视化对比

使用matplotlib可视化展示B刀补和C刀补的区别
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Arc, FancyArrowPatch

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.b_compensation import calculate_b_compensation
from core.c_compensation import calculate_c_compensation


def plot_comparison(original_points, b_result, c_result, tool_radius, title="B刀补 vs C刀补 对比"):
    """
    绘制B刀补和C刀补的对比图

    Args:
        original_points: 原始路径点
        b_result: B刀补结果
        c_result: C刀补结果
        tool_radius: 刀具半径
        title: 图表标题
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # 绘制原始路径
    orig_x = [p[0] for p in original_points]
    orig_y = [p[1] for p in original_points]

    # 左图：B刀补
    ax1.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

    b_x = [p[0] for p in b_result]
    b_y = [p[1] for p in b_result]
    ax1.plot(b_x, b_y, 'r-', linewidth=2, label='B刀补路径', marker='s', markersize=6)

    # 绘制刀具位置（圆）
    for i, (x, y) in enumerate(b_result):
        if i % 3 == 0:  # 每隔3个点绘制一个刀具圆
            circle = plt.Circle((x, y), tool_radius, color='red', alpha=0.2, linestyle='--')
            ax1.add_patch(circle)

    ax1.set_xlabel('X (mm)', fontsize=12)
    ax1.set_ylabel('Y (mm)', fontsize=12)
    ax1.set_title('B刀补 (直线过渡)', fontsize=14, fontweight='bold')
    ax1.legend(loc='best', fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')

    # 右图：C刀补
    ax2.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

    c_x = [p[0] for p in c_result]
    c_y = [p[1] for p in c_result]
    ax2.plot(c_x, c_y, 'g-', linewidth=2, label='C刀补路径', marker='s', markersize=6)

    # 绘制刀具位置（圆）
    for i, (x, y) in enumerate(c_result):
        if i % 5 == 0:  # 每隔5个点绘制一个刀具圆
            circle = plt.Circle((x, y), tool_radius, color='green', alpha=0.2, linestyle='--')
            ax2.add_patch(circle)

    ax2.set_xlabel('X (mm)', fontsize=12)
    ax2.set_ylabel('Y (mm)', fontsize=12)
    ax2.set_title('C刀补 (圆弧过渡)', fontsize=14, fontweight='bold')
    ax2.legend(loc='best', fontsize=10)
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')

    # 统一坐标轴范围
    all_x = orig_x + b_x + c_x
    all_y = orig_y + b_y + c_y
    margin = tool_radius * 3
    x_min, x_max = min(all_x) - margin, max(all_x) + margin
    y_min, y_max = min(all_y) - margin, max(all_y) + margin

    ax1.set_xlim(x_min, x_max)
    ax1.set_ylim(y_min, y_max)
    ax2.set_xlim(x_min, x_max)
    ax2.set_ylim(y_min, y_max)

    plt.suptitle(title, fontsize=16, fontweight='bold')
    plt.tight_layout()
    return fig


def plot_single_comparison(original_points, b_result, c_result, tool_radius, title="B刀补 vs C刀补 对比"):
    """
    在同一张图上绘制B刀补和C刀补的对比

    Args:
        original_points: 原始路径点
        b_result: B刀补结果
        c_result: C刀补结果
        tool_radius: 刀具半径
        title: 图表标题
    """
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # 绘制原始路径
    orig_x = [p[0] for p in original_points]
    orig_y = [p[1] for p in original_points]
    ax.plot(orig_x, orig_y, 'b-', linewidth=3, label='原始路径', marker='o', markersize=10, zorder=3)

    # 绘制B刀补路径
    b_x = [p[0] for p in b_result]
    b_y = [p[1] for p in b_result]
    ax.plot(b_x, b_y, 'r--', linewidth=2, label='B刀补路径', marker='s', markersize=8, zorder=2)

    # 绘制C刀补路径
    c_x = [p[0] for p in c_result]
    c_y = [p[1] for p in c_result]
    ax.plot(c_x, c_y, 'g-', linewidth=2, label='C刀补路径', marker='^', markersize=8, zorder=2)

    # 设置图形属性
    ax.set_xlabel('X (mm)', fontsize=12)
    ax.set_ylabel('Y (mm)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')

    # 设置坐标轴范围
    all_x = orig_x + b_x + c_x
    all_y = orig_y + b_y + c_y
    margin = tool_radius * 3
    ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
    ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

    plt.tight_layout()
    return fig


def demo_l_shape_comparison():
    """演示L形路径的B刀补 vs C刀补对比"""
    print("=" * 60)
    print("演示1: L形路径 B刀补 vs C刀补 对比")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    tool_radius = 5.0

    # 计算补偿路径
    result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
    result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 绘制对比图
    fig1 = plot_comparison(
        points, result_b, result_c, tool_radius,
        title=f"L形路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig1.savefig('b_vs_c_l_shape_separate.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_l_shape_separate.png")

    # 绘制单图对比
    fig2 = plot_single_comparison(
        points, result_b, result_c, tool_radius,
        title=f"L形路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig2.savefig('b_vs_c_l_shape_combined.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_l_shape_combined.png")

    plt.show()


def demo_rectangle_comparison():
    """演示矩形路径的B刀补 vs C刀补对比"""
    print("\n" + "=" * 60)
    print("演示2: 矩形路径 B刀补 vs C刀补 对比")
    print("=" * 60)

    # 矩形路径
    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    tool_radius = 5.0

    # 计算补偿路径
    result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
    result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 绘制对比图
    fig1 = plot_comparison(
        points, result_b, result_c, tool_radius,
        title=f"矩形路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig1.savefig('b_vs_c_rectangle_separate.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_rectangle_separate.png")

    # 绘制单图对比
    fig2 = plot_single_comparison(
        points, result_b, result_c, tool_radius,
        title=f"矩形路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig2.savefig('b_vs_c_rectangle_combined.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_rectangle_combined.png")

    plt.show()


def demo_complex_path_comparison():
    """演示复杂路径的B刀补 vs C刀补对比"""
    print("\n" + "=" * 60)
    print("演示3: 复杂路径 B刀补 vs C刀补 对比")
    print("=" * 60)

    # 复杂路径（带多个拐角）
    points = [(0, 0), (60, 0), (60, 40), (30, 40), (30, 80), (0, 80)]
    tool_radius = 5.0

    # 计算补偿路径
    result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
    result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 绘制对比图
    fig1 = plot_comparison(
        points, result_b, result_c, tool_radius,
        title=f"复杂路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig1.savefig('b_vs_c_complex_separate.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_complex_separate.png")

    # 绘制单图对比
    fig2 = plot_single_comparison(
        points, result_b, result_c, tool_radius,
        title=f"复杂路径 B刀补 vs C刀补 对比 (R={tool_radius}mm)"
    )
    fig2.savefig('b_vs_c_complex_combined.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_complex_combined.png")

    plt.show()


def demo_different_radii_comparison():
    """演示不同刀具半径的B刀补 vs C刀补对比"""
    print("\n" + "=" * 60)
    print("演示4: 不同刀具半径 B刀补 vs C刀补 对比")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    radii = [2.0, 5.0, 10.0, 15.0]

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.flatten()

    for i, radius in enumerate(radii):
        ax = axes[i]

        # 计算补偿路径
        result_b, _ = calculate_b_compensation(points, radius, "G41")
        result_c, _ = calculate_c_compensation(points, radius, "G41")

        # 绘制原始路径
        orig_x = [p[0] for p in points]
        orig_y = [p[1] for p in points]
        ax.plot(orig_x, orig_y, 'b-', linewidth=3, label='原始路径', marker='o', markersize=8)

        # 绘制B刀补路径
        b_x = [p[0] for p in result_b]
        b_y = [p[1] for p in result_b]
        ax.plot(b_x, b_y, 'r--', linewidth=2, label='B刀补', marker='s', markersize=6)

        # 绘制C刀补路径
        c_x = [p[0] for p in result_c]
        c_y = [p[1] for p in result_c]
        ax.plot(c_x, c_y, 'g-', linewidth=2, label='C刀补', marker='^', markersize=6)

        # 设置图形属性
        ax.set_xlabel('X (mm)', fontsize=10)
        ax.set_ylabel('Y (mm)', fontsize=10)
        ax.set_title(f'刀具半径 R = {radius}mm', fontsize=12, fontweight='bold')
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')

        # 设置坐标轴范围
        all_x = orig_x + b_x + c_x
        all_y = orig_y + b_y + c_y
        margin = radius * 3
        ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
        ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

    plt.suptitle('不同刀具半径的 B刀补 vs C刀补 对比', fontsize=14, fontweight='bold')
    plt.tight_layout()
    fig.savefig('b_vs_c_radii_comparison.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_radii_comparison.png")

    plt.show()


def demo_corner_analysis():
    """演示拐角处的详细分析"""
    print("\n" + "=" * 60)
    print("演示5: 拐角处详细分析")
    print("=" * 60)

    # L形路径，便于观察拐角
    points = [(0, 0), (80, 0), (80, 60)]
    tool_radius = 5.0

    # 计算补偿路径
    result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
    result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # 左图：B刀补拐角分析
    ax1.plot([p[0] for p in points], [p[1] for p in points], 'b-', linewidth=3, label='原始路径')
    ax1.plot([p[0] for p in result_b], [p[1] for p in result_b], 'r-', linewidth=2, label='B刀补路径')

    # 标注拐角点
    corner = points[1]
    ax1.plot(corner[0], corner[1], 'ko', markersize=10, label='拐角点')

    # 标注B刀补交点
    if len(result_b) > 1:
        ax1.plot(result_b[1][0], result_b[1][1], 'rs', markersize=10, label='B刀补交点')

    ax1.set_xlabel('X (mm)', fontsize=12)
    ax1.set_ylabel('Y (mm)', fontsize=12)
    ax1.set_title('B刀补拐角分析\n(直线连接)', fontsize=14, fontweight='bold')
    ax1.legend(loc='best', fontsize=9)
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')

    # 右图：C刀补拐角分析
    ax2.plot([p[0] for p in points], [p[1] for p in points], 'b-', linewidth=3, label='原始路径')
    ax2.plot([p[0] for p in result_c], [p[1] for p in result_c], 'g-', linewidth=2, label='C刀补路径')

    # 标注拐角点
    ax2.plot(corner[0], corner[1], 'ko', markersize=10, label='拐角点')

    # 标注圆弧过渡点
    if len(result_c) > 2:
        # 找到拐角附近的点
        for j, (x, y) in enumerate(result_c):
            if 70 < x < 90 and 0 < y < 15:
                ax2.plot(x, y, 'g^', markersize=6, alpha=0.7)

    ax2.set_xlabel('X (mm)', fontsize=12)
    ax2.set_ylabel('Y (mm)', fontsize=12)
    ax2.set_title('C刀补拐角分析\n(圆弧过渡)', fontsize=14, fontweight='bold')
    ax2.legend(loc='best', fontsize=9)
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')

    # 统一坐标轴范围
    all_x = [p[0] for p in points] + [p[0] for p in result_b] + [p[0] for p in result_c]
    all_y = [p[1] for p in points] + [p[1] for p in result_b] + [p[1] for p in result_c]
    margin = tool_radius * 4
    x_min, x_max = min(all_x) - margin, max(all_x) + margin
    y_min, y_max = min(all_y) - margin, max(all_y) + margin

    ax1.set_xlim(x_min, x_max)
    ax1.set_ylim(y_min, y_max)
    ax2.set_xlim(x_min, x_max)
    ax2.set_ylim(y_min, y_max)

    plt.suptitle(f'拐角处详细分析 (R={tool_radius}mm)', fontsize=16, fontweight='bold')
    plt.tight_layout()
    fig.savefig('b_vs_c_corner_analysis.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_corner_analysis.png")

    plt.show()


def demo_path_length_comparison():
    """演示路径长度对比"""
    print("\n" + "=" * 60)
    print("演示6: 路径长度对比")
    print("=" * 60)

    # 不同路径
    test_cases = [
        ("直线", [(0, 0), (100, 0)]),
        ("L形", [(0, 0), (80, 0), (80, 60)]),
        ("矩形", [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]),
        ("Z形", [(0, 0), (50, 0), (50, 50), (100, 50)])
    ]

    tool_radius = 5.0

    # 计算路径长度
    def path_length(path):
        length = 0
        for i in range(len(path) - 1):
            dx = path[i+1][0] - path[i][0]
            dy = path[i+1][1] - path[i][1]
            length += np.sqrt(dx**2 + dy**2)
        return length

    # 收集数据
    names = []
    b_lengths = []
    c_lengths = []
    b_points = []
    c_points = []

    for name, points in test_cases:
        result_b, _ = calculate_b_compensation(points, tool_radius, "G41")
        result_c, _ = calculate_c_compensation(points, tool_radius, "G41")

        names.append(name)
        b_lengths.append(path_length(result_b))
        c_lengths.append(path_length(result_c))
        b_points.append(len(result_b))
        c_points.append(len(result_c))

    # 创建图形
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # 左图：路径长度对比
    x = np.arange(len(names))
    width = 0.35

    bars1 = ax1.bar(x - width/2, b_lengths, width, label='B刀补', color='red', alpha=0.7)
    bars2 = ax1.bar(x + width/2, c_lengths, width, label='C刀补', color='green', alpha=0.7)

    ax1.set_xlabel('路径类型', fontsize=12)
    ax1.set_ylabel('路径长度 (mm)', fontsize=12)
    ax1.set_title('路径长度对比', fontsize=14, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(names)
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar in bars1:
        height = bar.get_height()
        ax1.annotate(f'{height:.1f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)

    for bar in bars2:
        height = bar.get_height()
        ax1.annotate(f'{height:.1f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)

    # 右图：点数对比
    bars3 = ax2.bar(x - width/2, b_points, width, label='B刀补', color='red', alpha=0.7)
    bars4 = ax2.bar(x + width/2, c_points, width, label='C刀补', color='green', alpha=0.7)

    ax2.set_xlabel('路径类型', fontsize=12)
    ax2.set_ylabel('路径点数', fontsize=12)
    ax2.set_title('路径点数对比', fontsize=14, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(names)
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar in bars3:
        height = bar.get_height()
        ax2.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)

    for bar in bars4:
        height = bar.get_height()
        ax2.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)

    plt.suptitle(f'B刀补 vs C刀补 路径分析 (R={tool_radius}mm)', fontsize=16, fontweight='bold')
    plt.tight_layout()
    fig.savefig('b_vs_c_path_analysis.png', dpi=150, bbox_inches='tight')
    print("已保存: b_vs_c_path_analysis.png")

    plt.show()


def run_all_demos():
    """运行所有演示"""
    print("\n" + "=" * 60)
    print("B刀补 vs C刀补 可视化对比演示")
    print("=" * 60 + "\n")

    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong']
    plt.rcParams['axes.unicode_minus'] = False

    demo_l_shape_comparison()
    demo_rectangle_comparison()
    demo_complex_path_comparison()
    demo_different_radii_comparison()
    demo_corner_analysis()
    demo_path_length_comparison()

    print("\n" + "=" * 60)
    print("所有演示完成!")
    print("生成的图片文件:")
    print("  - b_vs_c_l_shape_separate.png")
    print("  - b_vs_c_l_shape_combined.png")
    print("  - b_vs_c_rectangle_separate.png")
    print("  - b_vs_c_rectangle_combined.png")
    print("  - b_vs_c_complex_separate.png")
    print("  - b_vs_c_complex_combined.png")
    print("  - b_vs_c_radii_comparison.png")
    print("  - b_vs_c_corner_analysis.png")
    print("  - b_vs_c_path_analysis.png")
    print("=" * 60)


if __name__ == "__main__":
    run_all_demos()