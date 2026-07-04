import re
import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class GCodeCommand:
    """G代码命令数据类"""
    line_number: int
    cmd: str  # G00, G01, G40, G41, G42等
    x: Optional[float] = None
    y: Optional[float] = None
    raw_text: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {
            "cmd": self.cmd,
            "line": self.line_number
        }
        if self.x is not None:
            result["x"] = self.x
        if self.y is not None:
            result["y"] = self.y
        return result


class GCodeParser:
    """G代码解析器

    支持命令：
    - G00: 快速定位
    - G01: 直线插补
    - G40: 取消刀具补偿
    - G41: 左刀具补偿
    - G42: 右刀具补偿
    """

    # 支持的G代码命令
    SUPPORTED_COMMANDS = {'G00', 'G01', 'G40', 'G41', 'G42'}

    def __init__(self):
        self.commands: List[GCodeCommand] = []
        self.errors: List[str] = []

    def parse(self, gcode_text: str) -> List[GCodeCommand]:
        """解析G代码文本

        Args:
            gcode_text: G代码文本内容

        Returns:
            解析后的命令列表
        """
        self.commands = []
        self.errors = []

        lines = gcode_text.strip().split('\n')

        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith(';') or line.startswith('('):
                continue  # 跳过空行和注释

            try:
                command = self._parse_line(line_num, line)
                if command:
                    self.commands.append(command)
            except Exception as e:
                self.errors.append(f"第{line_num}行解析错误: {str(e)}")

        return self.commands

    def _parse_line(self, line_num: int, line: str) -> Optional[GCodeCommand]:
        """解析单行G代码

        Args:
            line_num: 行号
            line: 单行G代码文本

        Returns:
            解析后的命令，如果无法解析则返回None
        """
        # 转换为大写并去除首尾空格
        line = line.upper().strip()

        # 移除行号（如果存在，如N100 G01 X50 Y0）
        line = re.sub(r'^N\d+\s*', '', line)

        # 匹配G代码命令
        g_match = re.search(r'G(\d+)', line)
        if not g_match:
            return None

        g_code = f"G{g_match.group(1)}"

        # 检查是否为支持的命令
        if g_code not in self.SUPPORTED_COMMANDS:
            return None

        # 提取X和Y参数
        x_match = re.search(r'X([+-]?\d*\.?\d+)', line)
        y_match = re.search(r'Y([+-]?\d*\.?\d+)', line)

        x = float(x_match.group(1)) if x_match else None
        y = float(y_match.group(1)) if y_match else None

        return GCodeCommand(
            line_number=line_num,
            cmd=g_code,
            x=x,
            y=y,
            raw_text=line
        )

    def to_json(self, indent: int = 2) -> str:
        """将解析结果转换为JSON格式

        Args:
            indent: JSON缩进空格数

        Returns:
            JSON格式字符串
        """
        result = [cmd.to_dict() for cmd in self.commands]
        return json.dumps(result, indent=indent, ensure_ascii=False)

    def to_list(self) -> List[Dict[str, Any]]:
        """将解析结果转换为字典列表

        Returns:
            字典列表
        """
        return [cmd.to_dict() for cmd in self.commands]

    def get_errors(self) -> List[str]:
        """获取解析错误列表

        Returns:
            错误信息列表
        """
        return self.errors

    def get_toolpath(self, start_x: float = 0, start_y: float = 0) -> List[tuple]:
        """根据G代码生成刀具路径点序列（仅适用于G00和G01）

        Args:
            start_x: 起始X坐标
            start_y: 起始Y坐标

        Returns:
            路径点列表 [(x, y), ...]
        """
        path_points = [(start_x, start_y)]
        current_x, current_y = start_x, start_y

        for cmd in self.commands:
            if cmd.cmd in ['G00', 'G01']:
                if cmd.x is not None:
                    current_x = cmd.x
                if cmd.y is not None:
                    current_y = cmd.y
                next_point = (current_x, current_y)
                if next_point != path_points[-1]:
                    path_points.append(next_point)

        return path_points


def parse_gcode(gcode_text: str) -> List[Dict[str, Any]]:
    """便捷函数：解析G代码并返回字典列表

    Args:
        gcode_text: G代码文本

    Returns:
        解析结果字典列表
    """
    parser = GCodeParser()
    parser.parse(gcode_text)
    return parser.to_list()
