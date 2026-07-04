#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C刀补算法可视化

使用matplotlib可视化展示C刀补算法的效果
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Arc

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.c_compensation import CCompensation, CompensationDirection, calculate_c_compensation


def plot_compensation(original_points, compensated_points, tool_radius, title="C刀补可视化"):
    """
    绘制刀具补偿路径

    Args:
        original_points: 原始路径点
        compensated_points: 补偿后路径点
        tool_radius: 刀具半径
        title: 图表标题
    """
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # 绘制原始路径
    orig_x = [p[0] for p in original_points]
    orig_y = [p[1] for p in original_points]
    ax.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

    # 绘制补偿路径
    comp_x = [p[0] for p in compensated_points]
    comp_y = [p[1] for p in compensated_points]
    ax.plot(comp_x, comp_y, 'r-', linewidth=2, label='补偿路径', marker='s', markersize=6)

    # 绘制刀具位置（圆）
    for i, (x, y) in enumerate(compensated_points):
        if i % 5 == 0:  # 每隔5个点绘制一个刀具圆
            circle = plt.Circle((x, y), tool_radius, color='gray', alpha=0.3, linestyle='--')
            ax.add_patch(circle)

    # 设置图形属性
    ax.set_xlabel('X (mm)', fontsize=12)
    ax.set_ylabel('Y (mm)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')

    # 设置坐标轴范围
    all_x = orig_x + comp_x
    all_y = orig_y + comp_y
    margin = tool_radius * 3
    ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
    ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

    plt.tight_layout()
    return fig


def demo_rectangle():
    """演示矩形路径的C刀补"""
    print("=" * 60)
    print("演示1: 矩形路径C刀补")
    print("=" * 60)

    # 矩形路径
    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    tool_radius = 5.0

    # 计算补偿路径
    result_g41, _ = calculate_c_compensation(points, tool_radius, "G41")
    result_g42, _ = calculate_c_compensation(points, tool_radius, "G42")

    # 绘制G41
    fig1 = plot_compensation(
        points, result_g41, tool_radius,
        title=f"矩形路径C刀补 (G41左刀补, R={tool_radius}mm)"
    )
    fig1.savefig('c_compensation_rectangle_g41.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_rectangle_g41.png")

    # 绘制G42
    fig2 = plot_compensation(
        points, result_g42, tool_radius,
        title=f"矩形路径C刀补 (G42右刀补, R={tool_radius}mm)"
    )
    fig2.savefig('c_compensation_rectangle_g42.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_rectangle_g42.png")

    plt.show()


def demo_l_shape():
    """演示L形路径的C刀补"""
    print("\n" + "=" * 60)
    print("演示2: L形路径C刀补")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    tool_radius = 5.0

    # 计算补偿路径
    result_g41, _ = calculate_c_compensation(points, tool_radius, "G41")
    result_g42, _ = calculate_c_compensation(points, tool_radius, "G42")

    # 绘制G41
    fig1 = plot_compensation(
        points, result_g41, tool_radius,
        title=f"L形路径C刀补 (G41左刀补, R={tool_radius}mm)"
    )
    fig1.savefig('c_compensation_l_shape_g41.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_l_shape_g41.png")

    # 绘制G42
    fig2 = plot_compensation(
        points, result_g42, tool_radius,
        title=f"L形路径C刀补 (G42右刀补, R={tool_radius}mm)"
    )
    fig2.savefig('c_compensation_l_shape_g42.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_l_shape_g42.png")

    plt.show()


def demo_complex_path():
    """演示复杂路径的C刀补"""
    print("\n" + "=" * 60)
    print("演示3: 复杂路径C刀补")
    print("=" * 60)

    # 复杂路径（带多个拐角）
    points = [(0, 0), (60, 0), (60, 40), (30, 40), (30, 80), (0, 80)]
    tool_radius = 5.0

    # 计算补偿路径
    result, _ = calculate_c_compensation(points, tool_radius, "G41")

    # 绘制
    fig = plot_compensation(
        points, result, tool_radius,
        title=f"复杂路径C刀补 (G41左刀补, R={tool_radius}mm)"
    )
    fig.savefig('c_compensation_complex.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_complex.png")

    plt.show()


def demo_different_radii():
    """演示不同刀具半径的效果"""
    print("\n" + "=" * 60)
    print("演示4: 不同刀具半径对比")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    radii = [2.0, 5.0, 10.0, 15.0]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    for i, radius in enumerate(radii):
        ax = axes[i]

        # 计算补偿路径
        result, _ = calculate_c_compensation(points, radius, "G41")

        # 绘制原始路径
        orig_x = [p[0] for p in points]
        orig_y = [p[1] for p in points]
        ax.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

        # 绘制补偿路径
        comp_x = [p[0] for p in result]
        comp_y = [p[1] for p in result]
        ax.plot(comp_x, comp_y, 'r-', linewidth=2, label='补偿路径', marker='s', markersize=6)

        # 设置图形属性
        ax.set_xlabel('X (mm)', fontsize=10)
        ax.set_ylabel('Y (mm)', fontsize=10)
        ax.set_title(f'刀具半径 R = {radius}mm', fontsize=12, fontweight='bold')
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')

        # 设置坐标轴范围
        all_x = orig_x + comp_x
        all_y = orig_y + comp_y
        margin = radius * 3
        ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
        ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

    plt.suptitle('不同刀具半径的C刀补效果对比 (G41左刀补)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    fig.savefig('c_compensation_radii_comparison.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_radii_comparison.png")

    plt.show()


def demo_g41_vs_g42():
    """演示G41和G42的区别"""
    print("\n" + "=" * 60)
    print("演示5: G41与G42对比")
    print("=" * 60)

    # L形路径
    points = [(0, 0), (80, 0), (80, 60)]
    tool_radius = 5.0

    # 计算补偿路径
    result_g41, _ = calculate_c_compensation(points, tool_radius, "G41")
    result_g42, _ = calculate_c_compensation(points, tool_radius, "G42")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # 绘制G41
    orig_x = [p[0] for p in points]
    orig_y = [p[1] for p in points]
    ax1.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

    comp_x = [p[0] for p in result_g41]
    comp_y = [p[1] for p in result_g41]
    ax1.plot(comp_x, comp_y, 'r-', linewidth=2, label='G41左刀补', marker='s', markersize=6)

    ax1.set_xlabel('X (mm)', fontsize=10)
    ax1.set_ylabel('Y (mm)', fontsize=10)
    ax1.set_title('G41 左刀补', fontsize=12, fontweight='bold')
    ax1.legend(loc='best', fontsize=9)
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')

    # 绘制G42
    ax2.plot(orig_x, orig_y, 'b-', linewidth=2, label='原始路径', marker='o', markersize=8)

    comp_x = [p[0] for p in result_g42]
    comp_y = [p[1] for p in result_g42]
    ax2.plot(comp_x, comp_y, 'g-', linewidth=2, label='G42右刀补', marker='s', markersize=6)

    ax2.set_xlabel('X (mm)', fontsize=10)
    ax2.set_ylabel('Y (mm)', fontsize=10)
    ax2.set_title('G42 右刀补', fontsize=12, fontweight='bold')
    ax2.legend(loc='best', fontsize=9)
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')

    # 统一坐标轴范围
    all_x = orig_x + [p[0] for p in result_g41] + [p[0] for p in result_g42]
    all_y = orig_y + [p[1] for p in result_g41] + [p[1] for p in result_g42]
    margin = tool_radius * 3
    x_min, x_max = min(all_x) - margin, max(all_x) + margin
    y_min, y_max = min(all_y) - margin, max(all_y) + margin

    ax1.set_xlim(x_min, x_max)
    ax1.set_ylim(y_min, y_max)
    ax2.set_xlim(x_min, x_max)
    ax2.set_ylim(y_min, y_max)

    plt.suptitle(f'G41左刀补 vs G42右刀补 (R={tool_radius}mm)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    fig.savefig('c_compensation_g41_vs_g42.png', dpi=150, bbox_inches='tight')
    print("已保存: c_compensation_g41_vs_g42.png")

    plt.show()


def run_all_demos():
    """运行所有演示"""
    print("\n" + "=" * 60)
    print("C刀补算法可视化演示")
    print("=" * 60 + "\n")

    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong']
    plt.rcParams['axes.unicode_minus'] = False

    demo_rectangle()
    demo_l_shape()
    demo_complex_path()
    demo_different_radii()
    demo_g41_vs_g42()

    print("\n" + "=" * 60)
    print("所有演示完成!")
    print("生成的图片文件:")
    print("  - c_compensation_rectangle_g41.png")
    print("  - c_compensation_rectangle_g42.png")
    print("  - c_compensation_l_shape_g41.png")
    print("  - c_compensation_l_shape_g42.png")
    print("  - c_compensation_complex.png")
    print("  - c_compensation_radii_comparison.png")
    print("  - c_compensation_g41_vs_g42.png")
    print("=" * 60)


if __name__ == "__main__":
    run_all_demos()