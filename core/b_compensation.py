"""
B刀补算法实现

B刀补（Basic Tool Compensation）是数控系统中常用的刀具补偿方式。
B刀补的过渡方式是圆弧过渡：读一段算一段，在拐角处用圆弧连接。

B刀补的特点：
1. 读一段算一段：逐段计算补偿路径
2. 圆弧过渡：所有拐角处用圆弧连接偏移端点
3. 尖角变圆角：加工后拐角变成圆弧

数学原理：
1. 直线段偏移：沿法向量方向偏移刀具半径
2. 拐角圆弧过渡：以拐角为圆心、刀具半径为半径画圆弧
3. 圆弧点到编程拐角的距离恒等于刀具半径

与C刀补的区别：
- B刀补：圆弧过渡，尖角变圆角，不易过切
- C刀补：直线交点过渡，保持尖角，可预报过切

作者：数控技术课程设计
日期：2026年
"""

import numpy as np
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum


class CompensationDirection(Enum):
    """刀具补偿方向枚举"""
    G41 = "左刀补"  # 刀具在工件左侧
    G42 = "右刀补"  # 刀具在工件右侧


@dataclass
class Point2D:
    """二维点"""
    x: float
    y: float

    def to_array(self) -> np.ndarray:
        """转换为numpy数组"""
        return np.array([self.x, self.y])

    @staticmethod
    def from_array(arr: np.ndarray) -> 'Point2D':
        """从numpy数组创建"""
        return Point2D(float(arr[0]), float(arr[1]))

    def distance_to(self, other: 'Point2D') -> float:
        """计算到另一点的距离"""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)


@dataclass
class LineSegment:
    """线段"""
    start: Point2D
    end: Point2D

    def to_vector(self) -> np.ndarray:
        """转换为向量"""
        return self.end.to_array() - self.start.to_array()

    def length(self) -> float:
        """计算长度"""
        return np.linalg.norm(self.to_vector())

    def unit_vector(self) -> np.ndarray:
        """单位方向向量"""
        v = self.to_vector()
        length = self.length()
        if length > 1e-10:
            return v / length
        return np.array([0.0, 0.0])


class BCompensation:
    """
    B刀补算法实现类

    B刀补的核心思想（读一段算一段，圆弧过渡）：
    1. 预读下一程序段，计算拐角位置
    2. 将每条线段沿法向量方向偏移刀具半径
    3. 所有拐角：在拐角处用圆弧连接两个偏移端点（保持尖角变圆角）

    数学公式：

    1. 法向量计算：
       对于向量 v = (vx, vy)
       左法向量 n_left = (-vy, vx) / |v|
       右法向量 n_right = (vy, -vx) / |v|

    2. 直线偏移：
       偏移后线段 = 原线段 + r * n
       其中 r 为刀具半径，n 为法向量

    3. 拐角圆弧过渡：
       圆心 = 原始拐角点
       半径 = 刀具半径
       起点 = segment1 的偏移端点
       终点 = segment2 的偏移端点
    """

    def __init__(self, tool_radius: float, direction: CompensationDirection):
        """
        初始化B刀补

        Args:
            tool_radius: 刀具半径（mm）
            direction: 刀补方向（G41左刀补/G42右刀补）
        """
        self.tool_radius = tool_radius
        self.direction = direction

        # 根据刀补方向确定法向量符号
        if direction == CompensationDirection.G41:
            self.normal_sign = 1.0
        else:
            self.normal_sign = -1.0

    def calculate_compensation(self, points: List[Tuple[float, float]]) -> Tuple[List[Tuple[float, float]], List[str]]:
        """
        计算B刀补路径

        Args:
            points: 轨迹点列表 [(x1, y1), (x2, y2), ...]

        Returns:
            (补偿后的刀具中心轨迹点列表, 警告信息列表)
        """
        points = self._remove_consecutive_duplicates(points)
        if len(points) < 2:
            return points, []

        # 转换为Point2D对象
        path_points = [Point2D(x, y) for x, y in points]

        # 计算补偿路径
        compensated_path = self._calculate_b_compensation(path_points)

        # 转换回元组列表
        return [(p.x, p.y) for p in compensated_path], []

    def _remove_consecutive_duplicates(
        self,
        points: List[Tuple[float, float]]
    ) -> List[Tuple[float, float]]:
        """去除连续重复点，避免零长度线段造成法向量为0。"""
        cleaned: List[Tuple[float, float]] = []
        for point in points:
            if not cleaned:
                cleaned.append(point)
                continue
            if Point2D(*point).distance_to(Point2D(*cleaned[-1])) >= 1e-9:
                cleaned.append(point)
        return cleaned

    def _calculate_b_compensation(self, points: List[Point2D]) -> List[Point2D]:
        """
        B刀补偿核心算法

        B刀补的过渡方式是圆弧过渡：
        1. 计算每条线段的单位方向向量和法向量
        2. 起点/终点：沿法向量偏移
        3. 中间点：用圆弧连接两个偏移端点
        4. 闭合路径：处理首尾拐角

        Args:
            points: 原始路径点列表

        Returns:
            补偿后的路径点列表
        """
        n = len(points)
        if n < 2:
            return points

        # 步骤1：计算线段向量和单位方向向量
        unit_vectors = []
        normals = []
        for i in range(n - 1):
            segment = LineSegment(points[i], points[i + 1])
            uv = segment.unit_vector()
            unit_vectors.append(uv)
            # 左法向量：(-vy, vx)
            normal = np.array([-uv[1], uv[0]])
            normals.append(normal * self.normal_sign)

        # 检测闭合路径
        is_closed = points[0].distance_to(points[-1]) < 1e-6

        # 步骤2：构建补偿路径
        result = []

        # 起点：使用第一条线段的法向量偏移
        start_offset = points[0].to_array() + self.tool_radius * normals[0]
        result.append(Point2D.from_array(start_offset))

        # 中间点：处理每个拐角
        for i in range(1, n - 1):
            corner = points[i]
            normal_prev = normals[i - 1]
            normal_next = normals[i]
            uv_prev = unit_vectors[i - 1]
            uv_next = unit_vectors[i]

            # 计算偏移端点
            P1 = corner.to_array() + self.tool_radius * normal_prev
            P2 = corner.to_array() + self.tool_radius * normal_next

            # B刀补：所有拐角都采用圆弧过渡，圆弧半径等于刀具半径。
            result.append(Point2D.from_array(P1))
            arc_points = self._generate_corner_arc(corner, P1, P2)
            result.extend(arc_points)

        # 闭合路径：处理首尾交汇拐角
        if is_closed and n >= 3:
            normal_last = normals[-1]
            normal_first = normals[0]
            uv_last = unit_vectors[-1]
            uv_first = unit_vectors[0]
            closing_corner = points[0]

            P1_close = closing_corner.to_array() + self.tool_radius * normal_last
            P2_close = closing_corner.to_array() + self.tool_radius * normal_first

            result.append(Point2D.from_array(P1_close))
            close_arc = self._generate_corner_arc(closing_corner, P1_close, P2_close)
            result.extend(close_arc)

            # 闭合路径首尾相连
            result.append(Point2D.from_array(result[0].to_array()))
        else:
            # 非闭合路径：终点使用最后一条线段的法向量偏移
            end_offset = points[-1].to_array() + self.tool_radius * normals[-1]
            result.append(Point2D.from_array(end_offset))

        return result

    def _is_outer_corner(self, uv_prev: np.ndarray, uv_next: np.ndarray) -> bool:
        """
        判断拐角是外角还是内角

        Args:
            uv_prev: 前一段方向向量
            uv_next: 后一段方向向量

        Returns:
            True 表示外角，False 表示内角
        """
        # 叉积：正值=左转，负值=右转
        cross = uv_prev[0] * uv_next[1] - uv_prev[1] * uv_next[0]

        if self.direction == CompensationDirection.G41:
            return cross > 0  # G41 + 左转 = 外角
        else:
            return cross < 0  # G42 + 右转 = 外角

    def _generate_corner_arc(
        self,
        corner: Point2D,
        P1: np.ndarray,
        P2: np.ndarray,
        num_points: int = 10
    ) -> List[Point2D]:
        """
        生成拐角处的圆弧过渡点

        Args:
            corner: 原始拐角点
            P1: 前一段偏移端点
            P2: 后一段偏移端点
            num_points: 圆弧插补点数

        Returns:
            圆弧上的点列表（不含P1，含P2）
        """
        center = corner.to_array()

        # 计算起始角和结束角
        start_angle = np.arctan2(P1[1] - center[1], P1[0] - center[0])
        end_angle = np.arctan2(P2[1] - center[1], P2[0] - center[0])

        # 采用较短圆弧连接两个偏移端点，避免在凹角处绕行270度。
        angle_diff = (end_angle - start_angle + np.pi) % (2 * np.pi) - np.pi

        # 生成圆弧点（从 P1 到 P2）
        arc_points = []
        for i in range(1, num_points + 1):
            t = i / num_points
            angle = start_angle + angle_diff * t
            x = center[0] + self.tool_radius * np.cos(angle)
            y = center[1] + self.tool_radius * np.sin(angle)
            arc_points.append(Point2D(x, y))

        return arc_points

    def _calculate_intersection_point(
        self,
        corner_point: Point2D,
        dir1: np.ndarray,
        dir2: np.ndarray,
        normal1: np.ndarray,
        normal2: np.ndarray
    ) -> np.ndarray:
        """
        计算两条偏移线段的交点

        这是B刀补的核心计算。两条偏移线段在拐角处相交，
        交点位置决定了刀具在拐角处的实际路径。

        数学公式：
        设原拐角点为P，两条线段方向为d1, d2，法向量为n1, n2
        偏移线段1：P + r*n1 + t1*d1
        偏移线段2：P + r*n2 + t2*d2

        联立方程求解t1, t2，得到交点坐标

        Args:
            corner_point: 拐角点
            dir1: 第一条线段方向向量
            dir2: 第二条线段方向向量
            normal1: 第一条线段法向量
            normal2: 第二条线段法向量

        Returns:
            交点坐标
        """
        # 计算两条偏移线段的起点
        P = corner_point.to_array()
        P1 = P + self.tool_radius * normal1  # 第一条偏移线段起点
        P2 = P + self.tool_radius * normal2  # 第二条偏移线段起点

        # 使用参数方程求交点
        # 偏移线段1：P1 + t1 * dir1
        # 偏移线段2：P2 + t2 * dir2
        #
        # 联立方程：
        # P1 + t1 * dir1 = P2 + t2 * dir2
        #
        # 整理得：
        # t1 * dir1 - t2 * dir2 = P2 - P1

        A = np.array([
            [dir1[0], -dir2[0]],
            [dir1[1], -dir2[1]]
        ])
        b = P2 - P1

        # 检查矩阵是否奇异（两线段平行）
        det = np.linalg.det(A)
        if abs(det) < 1e-10:
            # 平行情况：返回平均偏移点
            return (P1 + P2) / 2

        # 求解方程
        try:
            t = np.linalg.solve(A, b)
            # 计算交点
            intersection = P1 + t[0] * dir1
            return intersection
        except np.linalg.LinAlgError:
            # 求解失败：返回平均偏移点
            return (P1 + P2) / 2

    def get_compensation_info(self) -> Dict[str, Any]:
        """
        获取补偿信息

        Returns:
            包含补偿参数的字典
        """
        return {
            "type": "B刀补",
            "direction": self.direction.value,
            "tool_radius": self.tool_radius,
            "normal_sign": self.normal_sign
        }


def calculate_b_compensation(
    points: List[Tuple[float, float]],
    tool_radius: float,
    direction: str = "G41"
) -> Tuple[List[Tuple[float, float]], List[str]]:
    """
    B刀补便捷函数

    Args:
        points: 轨迹点列表 [(x1, y1), (x2, y2), ...]
        tool_radius: 刀具半径（mm）
        direction: 刀补方向，"G41"（左刀补）或"G42"（右刀补）

    Returns:
        (补偿后的刀具中心轨迹, 警告信息列表)

    Example:
        >>> points = [(0, 0), (100, 0), (100, 50)]
        >>> compensated, warnings = calculate_b_compensation(points, 5.0, "G41")
    """
    # 转换方向参数
    if direction == "G41":
        comp_dir = CompensationDirection.G41
    else:
        comp_dir = CompensationDirection.G42

    # 创建补偿器并计算
    compensator = BCompensation(tool_radius, comp_dir)
    return compensator.calculate_compensation(points)


def demo_b_compensation():
    """
    B刀补算法演示

    展示B刀补在不同情况下的效果
    """
    print("=" * 60)
    print("B刀补算法演示")
    print("=" * 60)

    # 测试1：简单矩形路径
    print("\n测试1：矩形路径")
    print("-" * 40)

    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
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

    # 测试2：带角度的路径
    print("\n\n测试2：L形路径")
    print("-" * 40)

    points = [(0, 0), (80, 0), (80, 60)]
    print(f"原始路径: {points}")

    result, _ = calculate_b_compensation(points, 5.0, "G41")
    print(f"\nG41左刀补结果:")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    print("\n" + "=" * 60)
    print("演示完成")
    print("=" * 60)


if __name__ == "__main__":
    demo_b_compensation()
