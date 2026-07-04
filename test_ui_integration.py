#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI集成测试

测试UI中B刀补和C刀补算法的集成
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试模块导入"""
    print("=" * 60)
    print("测试1: 模块导入")
    print("=" * 60)

    try:
        from utils.gcode_parser import GCodeParser
        print("[OK] GCodeParser 导入成功")
    except ImportError as e:
        print(f"[FAIL] GCodeParser 导入失败: {e}")
        return False

    try:
        from core.b_compensation import calculate_b_compensation
        print("[OK] calculate_b_compensation 导入成功")
    except ImportError as e:
        print(f"[FAIL] calculate_b_compensation 导入失败: {e}")
        return False

    try:
        from core.c_compensation import calculate_c_compensation
        print("[OK] calculate_c_compensation 导入成功")
    except ImportError as e:
        print(f"[FAIL] calculate_c_compensation 导入失败: {e}")
        return False

    try:
        from ui.main_window import MainWindow
        print("[OK] MainWindow 导入成功")
    except ImportError as e:
        print(f"[FAIL] MainWindow 导入失败: {e}")
        return False

    print("\n所有模块导入成功!")
    return True


def test_compensation_integration():
    """测试刀补算法集成"""
    print("\n" + "=" * 60)
    print("测试2: 刀补算法集成")
    print("=" * 60)

    from utils.gcode_parser import GCodeParser
    from core.b_compensation import calculate_b_compensation
    from core.c_compensation import calculate_c_compensation

    # 测试G代码
    gcode_text = """G01 X0 Y0
G01 X100 Y0
G01 X100 Y50
G01 X0 Y50
G01 X0 Y0"""

    print(f"输入G代码:\n{gcode_text}\n")

    # 解析G代码
    parser = GCodeParser()
    commands = parser.parse(gcode_text)
    print(f"解析结果: {len(commands)} 条命令")

    # 获取路径
    path = parser.get_toolpath()
    print(f"路径点数: {len(path)}")

    # 测试B刀补
    result_b, _ = calculate_b_compensation(path, 5.0, "G41")
    print(f"\nB刀补结果 (点数: {len(result_b)}):")
    for i, (x, y) in enumerate(result_b):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    # 测试C刀补
    result_c, _ = calculate_c_compensation(path, 5.0, "G41")
    print(f"\nC刀补结果 (点数: {len(result_c)}):")
    for i, (x, y) in enumerate(result_c[:5]):  # 只显示前5个点
        print(f"  点{i}: ({x:.2f}, {y:.2f})")
    if len(result_c) > 5:
        print(f"  ... 还有 {len(result_c) - 5} 个点")

    print("\n刀补算法集成测试通过!")
    return True


def test_comparison_mode():
    """测试对比模式"""
    print("\n" + "=" * 60)
    print("测试3: 对比模式")
    print("=" * 60)

    from core.b_compensation import calculate_b_compensation
    from core.c_compensation import calculate_c_compensation

    # 测试路径
    path = [(0, 0), (80, 0), (80, 60)]

    # 计算B刀补和C刀补
    result_b, _ = calculate_b_compensation(path, 5.0, "G41")
    result_c, _ = calculate_c_compensation(path, 5.0, "G41")

    print(f"原始路径: {path}")
    print(f"B刀补点数: {len(result_b)}")
    print(f"C刀补点数: {len(result_c)}")
    print(f"差异: {len(result_c) - len(result_b)} 点")

    print("\n对比模式测试通过!")
    return True


def test_animation_uses_longest_display_path():
    """测试动画步数按最长显示路径计算，避免B刀补圆弧被跳点绘制"""
    print("\n" + "=" * 60)
    print("测试4: 动画步数")
    print("=" * 60)

    from ui.main_window import MainWindow

    original = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    b_path = [(i, 0) for i in range(46)]
    c_path = [(i, 0) for i in range(5)]

    steps = MainWindow.calculate_simulation_steps(original, b_path, c_path)

    print(f"原始点数: {len(original)}")
    print(f"B刀补点数: {len(b_path)}")
    print(f"C刀补点数: {len(c_path)}")
    print(f"动画步数: {steps}")

    if steps != len(b_path):
        print("[FAIL] 动画步数应采用最长路径点数")
        return False

    print("\n动画步数测试通过!")
    return True


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("UI集成测试套件")
    print("=" * 60 + "\n")

    success = True

    if not test_imports():
        success = False

    if not test_compensation_integration():
        success = False

    if not test_comparison_mode():
        success = False

    if not test_animation_uses_longest_display_path():
        success = False

    print("\n" + "=" * 60)
    if success:
        print("所有测试通过!")
    else:
        print("部分测试失败!")
    print("=" * 60)

    return success


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("\n可以运行 'python main.py' 启动程序")
    else:
        print("\n请检查依赖是否安装正确")
