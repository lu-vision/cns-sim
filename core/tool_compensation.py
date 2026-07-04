import math
import numpy as np
from typing import List, Tuple
from enum import Enum


class CompensationType(Enum):
    B_COMPENSATION = "B刀补"
    C_COMPENSATION = "C刀补"


class CompensationDirection(Enum):
    G41 = "左刀补"
    G42 = "右刀补"


class ToolCompensation:
    """刀具补偿计算类"""

    def __init__(self, tool_radius: float, comp_type: CompensationType, direction: CompensationDirection):
        self.tool_radius = tool_radius
        self.comp_type = comp_type
        self.direction = direction

    def calculate_compensation(self, path_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """计算刀具补偿路径"""
        if len(path_points) < 2:
            return path_points

        if self.comp_type == CompensationType.B_COMPENSATION:
            return self._calculate_b_compensation(path_points)
        else:
            return self._calculate_c_compensation(path_points)

    def _calculate_b_compensation(self, path_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """计算B刀补路径
        B刀补：在每个节点处进行简单的直线偏移，拐角处可能产生间断
        """
        compensated_path = []

        for i in range(len(path_points)):
            if i == 0:
                # 起点：根据第一段线段方向偏移
                offset_point = self._offset_start_point(path_points[0], path_points[1])
                compensated_path.append(offset_point)
            elif i == len(path_points) - 1:
                # 终点：根据最后一段线段方向偏移
                offset_point = self._offset_end_point(path_points[-2], path_points[-1])
                compensated_path.append(offset_point)
            else:
                # 中间点：分别计算前后线段的偏移点
                prev_offset = self._offset_line_segment(path_points[i-1], path_points[i])[1]
                next_offset = self._offset_line_segment(path_points[i], path_points[i+1])[0]

                # B刀补：取两个偏移点的中点（简化处理）
                mid_x = (prev_offset[0] + next_offset[0]) / 2
                mid_y = (prev_offset[1] + next_offset[1]) / 2
                compensated_path.append((mid_x, mid_y))

        return compensated_path

    def _calculate_c_compensation(self, path_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """计算C刀补路径
        C刀补：在拐角处添加圆弧过渡，保证连续切削
        """
        if len(path_points) < 3:
            return self._calculate_b_compensation(path_points)

        compensated_path = []
        compensated_path.append(self._offset_start_point(path_points[0], path_points[1]))

        for i in range(1, len(path_points) - 1):
            prev_point = path_points[i-1]
            current_point = path_points[i]
            next_point = path_points[i+1]

            # 计算前后线段的偏移
            prev_segment = self._offset_line_segment(prev_point, current_point)
            next_segment = self._offset_line_segment(current_point, next_point)

            # 计算拐角类型（内角/外角）
            corner_type = self._determine_corner_type(prev_point, current_point, next_point)

            if corner_type == "outer":
                # 外角：添加圆弧过渡
                arc_points = self._generate_corner_arc(
                    prev_segment[1], next_segment[0],
                    current_point, self.tool_radius
                )
                compensated_path.extend(arc_points)
            else:
                # 内角：直接连接
                compensated_path.append(prev_segment[1])
                compensated_path.append(next_segment[0])

        compensated_path.append(self._offset_end_point(path_points[-2], path_points[-1]))

        return compensated_path

    def _offset_start_point(self, start: Tuple[float, float], end: Tuple[float, float]) -> Tuple[float, float]:
        """偏移起点"""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx**2 + dy**2)

        if length == 0:
            return start

        # 计算垂直方向（根据刀补方向）
        if self.direction == CompensationDirection.G41:
            perp_x = -dy / length
            perp_y = dx / length
        else:
            perp_x = dy / length
            perp_y = -dx / length

        return (start[0] + perp_x * self.tool_radius,
                start[1] + perp_y * self.tool_radius)

    def _offset_end_point(self, start: Tuple[float, float], end: Tuple[float, float]) -> Tuple[float, float]:
        """偏移终点"""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx**2 + dy**2)

        if length == 0:
            return end

        # 计算垂直方向（根据刀补方向）
        if self.direction == CompensationDirection.G41:
            perp_x = -dy / length
            perp_y = dx / length
        else:
            perp_x = dy / length
            perp_y = -dx / length

        return (end[0] + perp_x * self.tool_radius,
                end[1] + perp_y * self.tool_radius)

    def _offset_line_segment(self, start: Tuple[float, float], end: Tuple[float, float]) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        """偏移整个线段"""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.sqrt(dx**2 + dy**2)

        if length == 0:
            return start, end

        # 计算垂直方向（根据刀补方向）
        if self.direction == CompensationDirection.G41:
            perp_x = -dy / length
            perp_y = dx / length
        else:
            perp_x = dy / length
            perp_y = -dx / length

        offset_start = (start[0] + perp_x * self.tool_radius,
                        start[1] + perp_y * self.tool_radius)
        offset_end = (end[0] + perp_x * self.tool_radius,
                      end[1] + perp_y * self.tool_radius)

        return offset_start, offset_end

    def _determine_corner_type(self, prev: Tuple[float, float], current: Tuple[float, float],
                              next_point: Tuple[float, float]) -> str:
        """判断拐角类型（内角/外角）"""
        # 计算两个向量
        v1 = (current[0] - prev[0], current[1] - prev[1])
        v2 = (next_point[0] - current[0], next_point[1] - current[1])

        # 计算叉积
        cross_product = v1[0] * v2[1] - v1[1] * v2[0]

        # 根据刀补方向判断内角/外角
        if self.direction == CompensationDirection.G41:
            return "outer" if cross_product > 0 else "inner"
        else:
            return "outer" if cross_product < 0 else "inner"

    def _generate_corner_arc(self, start: Tuple[float, float], end: Tuple[float, float],
                            center: Tuple[float, float], radius: float) -> List[Tuple[float, float]]:
        """生成拐角处的圆弧点"""
        # 计算起始角和结束角
        start_angle = math.atan2(start[1] - center[1], start[0] - center[0])
        end_angle = math.atan2(end[1] - center[1], end[0] - center[0])

        # 确定旋转方向
        cross = (start[0] - center[0]) * (end[1] - center[1]) - (start[1] - center[1]) * (end[0] - center[0])

        if cross > 0:
            # 逆时针
            if end_angle <= start_angle:
                end_angle += 2 * math.pi
        else:
            # 顺时针
            if end_angle >= start_angle:
                end_angle -= 2 * math.pi

        # 生成圆弧点
        num_points = 10
        points = []
        for i in range(num_points + 1):
            angle = start_angle + (end_angle - start_angle) * i / num_points
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            points.append((x, y))

        return points