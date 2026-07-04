#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试模块导入
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试所有模块是否能正确导入"""
    print("测试模块导入...")

    try:
        from PyQt5.QtWidgets import QApplication
        print("[OK] PyQt5 导入成功")
    except ImportError as e:
        print(f"[FAIL] PyQt5 导入失败: {e}")
        return False

    try:
        import matplotlib
        print("[OK] matplotlib 导入成功")
    except ImportError as e:
        print(f"[FAIL] matplotlib 导入失败: {e}")
        return False

    try:
        import numpy as np
        print("[OK] numpy 导入成功")
    except ImportError as e:
        print(f"[FAIL] numpy 导入失败: {e}")
        return False

    try:
        from utils.gcode_parser import GCodeParser
        print("[OK] GCodeParser 导入成功")
    except ImportError as e:
        print(f"[FAIL] GCodeParser 导入失败: {e}")
        return False

    try:
        from core.tool_compensation import ToolCompensation, CompensationType, CompensationDirection
        print("[OK] ToolCompensation 导入成功")
    except ImportError as e:
        print(f"[FAIL] ToolCompensation 导入失败: {e}")
        return False

    try:
        from ui.main_window import MainWindow
        print("[OK] MainWindow 导入成功")
    except ImportError as e:
        print(f"[FAIL] MainWindow 导入失败: {e}")
        return False

    print("\n所有模块导入成功！")
    return True

if __name__ == "__main__":
    success = test_imports()
    if success:
        print("\n可以运行 'python main.py' 启动程序")
    else:
        print("\n请检查依赖是否安装正确")