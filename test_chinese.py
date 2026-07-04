#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试matplotlib中文显示
"""

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.font_manager

# 设置中文字体
font_list = ['SimHei', 'Microsoft YaHei', 'STSong', 'FangSong', 'KaiTi']

font_found = False
for font_name in font_list:
    try:
        matplotlib.rcParams['font.sans-serif'] = [font_name] + matplotlib.rcParams['font.sans-serif']
        matplotlib.rcParams['axes.unicode_minus'] = False

        # 测试字体
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.set_title('刀具补偿轨迹仿真测试', fontsize=14)
        ax.set_xlabel('X坐标', fontsize=12)
        ax.set_ylabel('Y坐标', fontsize=12)

        # 绘制测试图形
        x = [0, 50, 50, 0, 0]
        y = [0, 0, 50, 50, 0]
        ax.plot(x, y, 'b-', linewidth=2, label='测试轨迹')
        ax.legend()
        ax.grid(True)

        plt.tight_layout()
        plt.savefig('test_chinese_output.png', dpi=150, bbox_inches='tight')
        plt.show()

        print(f"成功使用字体: {font_name}")
        print("测试图片已保存为: test_chinese_output.png")
        font_found = True
        break
    except Exception as e:
        print(f"字体 {font_name} 测试失败: {e}")
        continue

if not font_found:
    print("警告: 未找到合适的中文字体")
    print("请安装中文字体，如: SimHei, Microsoft YaHei 等")