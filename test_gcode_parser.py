#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
G代码解析器测试案例
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.gcode_parser import GCodeParser, parse_gcode


def test_basic_parsing():
    """测试基本解析功能"""
    print("=" * 50)
    print("测试1: 基本解析功能")
    print("=" * 50)

    gcode_text = """G00 X0 Y0
G01 X50 Y0
G01 X50 Y50
G01 X0 Y50
G01 X0 Y0"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print(f"解析结果: {len(commands)} 条命令")

    for cmd in commands:
        print(f"  行{cmd.line_number}: {cmd.cmd} X={cmd.x} Y={cmd.y}")

    print()


def test_json_output():
    """测试JSON输出格式"""
    print("=" * 50)
    print("测试2: JSON输出格式")
    print("=" * 50)

    gcode_text = """G01 X50 Y0
G01 X50 Y50
G01 X0 Y50"""

    parser = GCodeParser()
    parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("JSON输出:")
    print(parser.to_json())
    print()


def test_tool_compensation_commands():
    """测试刀具补偿命令"""
    print("=" * 50)
    print("测试3: 刀具补偿命令 (G40, G41, G42)")
    print("=" * 50)

    gcode_text = """G41 X10 Y10
G01 X50 Y0
G01 X50 Y50
G40 X0 Y0"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("解析结果:")

    for cmd in commands:
        print(f"  {cmd.cmd}", end="")
        if cmd.x is not None:
            print(f" X={cmd.x}", end="")
        if cmd.y is not None:
            print(f" Y={cmd.y}", end="")
        print()

    print()


def test_list_output():
    """测试列表输出格式"""
    print("=" * 50)
    print("测试4: 列表输出格式")
    print("=" * 50)

    gcode_text = """G00 X0 Y0
G01 X100 Y0
G01 X100 Y100"""

    result = parse_gcode(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("列表输出:")
    for item in result:
        print(f"  {item}")

    print()


def test_comments_and_empty_lines():
    """测试注释和空行处理"""
    print("=" * 50)
    print("测试5: 注释和空行处理")
    print("=" * 50)

    gcode_text = """; 这是注释
G01 X10 Y10

(这也是注释)
G01 X20 Y20

; 另一个注释
G01 X30 Y30"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print(f"解析结果: {len(commands)} 条命令 (应忽略注释和空行)")

    for cmd in commands:
        print(f"  {cmd.cmd} X={cmd.x} Y={cmd.y}")

    print()


def test_line_numbers():
    """测试行号处理"""
    print("=" * 50)
    print("测试6: 行号处理")
    print("=" * 50)

    gcode_text = """N10 G01 X10 Y10
N20 G01 X20 Y20
N30 G01 X30 Y30"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("解析结果:")

    for cmd in commands:
        print(f"  行号{cmd.line_number}: {cmd.cmd} X={cmd.x} Y={cmd.y}")

    print()


def test_error_handling():
    """测试错误处理"""
    print("=" * 50)
    print("测试7: 错误处理")
    print("=" * 50)

    gcode_text = """G01 X10 Y10
G99 X20 Y20
G01 X30 Y30"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print(f"解析结果: {len(commands)} 条有效命令")

    if parser.errors:
        print("错误信息:")
        for error in parser.errors:
            print(f"  {error}")

    print()


def test_complex_example():
    """测试复杂示例"""
    print("=" * 50)
    print("测试8: 复杂示例 - 完整加工流程")
    print("=" * 50)

    gcode_text = """; 数控加工程序
G00 X0 Y0
G41 X5 Y5
G01 X50 Y0
G01 X50 Y50
G01 X0 Y50
G01 X0 Y0
G40 X-5 Y-5"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("JSON格式输出:")
    print(parser.to_json())

    print("\n路径点序列:")
    toolpath = parser.get_toolpath()
    for i, point in enumerate(toolpath):
        print(f"  点{i}: ({point[0]}, {point[1]})")

    print()


def test_real_world_example():
    """测试实际加工示例"""
    print("=" * 50)
    print("测试9: 实际加工示例 - 矩形轮廓")
    print("=" * 50)

    gcode_text = """G00 X-10 Y-10
G41 X0 Y0
G01 X100 Y0
G01 X100 Y50
G01 X0 Y50
G01 X0 Y0
G40 X-10 Y-10"""

    parser = GCodeParser()
    commands = parser.parse(gcode_text)

    print(f"输入G代码:\n{gcode_text}\n")
    print("解析结果:")
    for cmd in commands:
        print(f"  {cmd.cmd}", end="")
        if cmd.x is not None:
            print(f" X={cmd.x}", end="")
        if cmd.y is not None:
            print(f" Y={cmd.y}", end="")
        print()

    print(f"\nJSON输出:\n{parser.to_json()}")

    print()


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("G代码解析器测试套件")
    print("=" * 60 + "\n")

    test_basic_parsing()
    test_json_output()
    test_tool_compensation_commands()
    test_list_output()
    test_comments_and_empty_lines()
    test_line_numbers()
    test_error_handling()
    test_complex_example()
    test_real_world_example()

    print("=" * 60)
    print("所有测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()