"""
C刀补算法实现（修正版）

C刀补（直线交点过渡刀具补偿）是数控系统中常用的刀具补偿方式。
C刀补的过渡方式是直线交点过渡：读两段算两段，同时计算相邻两段的交点。

C刀补的特点：
1. 读两段算两段：同时预读相邻两段来计算拐角
2. 直线交点过渡：所有拐角处用偏移线交点连接
3. 保持尖角：加工后拐角保持原始形状
4. 可预报过切：能提前检测到过切风险

数学原理：
1. 直线段偏移：沿法向量方向偏移刀具半径
2. 交点计算：联立两条偏移线方程求解交点
3. 所有拐角统一处理：不分内角外角，一律用交点

与B刀补的区别：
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


class CCompensation:
    """
    C刀补算法实现类

    C刀补的核心思想（读两段算两段，直线交点过渡）：
    1. 将每条线段沿法向量方向偏移刀具半径
    2. 所有拐角：计算偏移线交点，直线连接
    3. 可预报过切，但内轮廓易过切

    数学公式：

    1. 法向量计算：
       对于向量 v = (vx, vy)
       左法向量 n_left = (-vy, vx) / |v|
       右法向量 n_right = (vy, -vx) / |v|

    2. 直线偏移：
       偏移后线段 = 原线段 + r * n
       其中 r 为刀具半径，n 为法向量

    3. 拐角处理（所有拐角统一）：
       计算两条偏移线的交点
       偏移线1：P + r*n1 + t1*d1
       偏移线2：P + r*n2 + t2*d2
       联立方程求解交点
    """

    def __init__(self, tool_radius: float, direction: CompensationDirection):
        """
        初始化C刀补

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
        计算C刀补路径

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
        compensated_path, warnings = self._calculate_c_compensation(path_points)

        # 转换回元组列表
        return [(p.x, p.y) for p in compensated_path], warnings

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

    def _calculate_c_compensation(self, points: List[Point2D]) -> Tuple[List[Point2D], List[str]]:
        """
        C刀补偿核心算法

        算法步骤：
        1. 计算每条线段的单位方向向量和法向量
        2. 起点/终点：沿法向量偏移
        3. 中间点：计算偏移线交点（所有拐角统一使用直线交点过渡）
        4. 闭合路径：处理首尾拐角

        Args:
            points: 原始路径点列表

        Returns:
            (补偿后的路径点列表, 警告信息列表)
        """
        n = len(points)
        warnings: List[str] = []
        if n < 2:
            return points, warnings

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

        # 干涉检测
        interference = self._check_interference(points, unit_vectors, normals)
        warnings.extend(interference)

        # 步骤2：构建补偿路径
        result = []

        if is_closed and n >= 3:
            normal_last = normals[-1]
            normal_first = normals[0]
            uv_last = unit_vectors[-1]
            uv_first = unit_vectors[0]
            closing_corner = points[0]

            close_intersection = self._calculate_intersection(
                closing_corner, uv_last, uv_first, normal_last, normal_first,
                seg1_len=points[0].distance_to(points[-2]),
                seg2_len=points[1].distance_to(points[0])
            )
            result.append(Point2D.from_array(close_intersection))
        else:
            # 非闭合路径起点：使用第一条线段的法向量偏移
            start_offset = points[0].to_array() + self.tool_radius * normals[0]
            result.append(Point2D.from_array(start_offset))

        # 中间点：所有拐角统一使用直线交点过渡
        for i in range(1, n - 1):
            corner = points[i]
            normal_prev = normals[i - 1]
            normal_next = normals[i]
            uv_prev = unit_vectors[i - 1]
            uv_next = unit_vectors[i]

            # C刀补：计算偏移线交点（带有效性检查）
            intersection = self._calculate_intersection(
                corner, uv_prev, uv_next, normal_prev, normal_next,
                seg1_len=points[i].distance_to(points[i - 1]),
                seg2_len=points[i + 1].distance_to(points[i])
            )
            result.append(Point2D.from_array(intersection))

        # 闭合路径：处理首尾交汇拐角
        if is_closed and n >= 3:
            # 闭合路径首尾相连
            result.append(Point2D.from_array(result[0].to_array()))
        else:
            # 非闭合路径：终点使用最后一条线段的法向量偏移
            end_offset = points[-1].to_array() + self.tool_radius * normals[-1]
            result.append(Point2D.from_array(end_offset))

        return result, warnings

    def _check_interference(
        self,
        points: List[Point2D],
        unit_vectors: List[np.ndarray],
        normals: List[np.ndarray]
    ) -> List[str]:
        """
        检测刀具半径是否会导致干涉

        C刀补对所有拐角使用直线交点过渡，
        检查每个拐角处的交点是否在合理范围内。

        Args:
            points: 原始路径点
            unit_vectors: 单位方向向量
            normals: 法向量

        Returns:
            警告信息列表
        """
        warnings = []
        n = len(points)

        # 检查所有中间拐角
        for i in range(1, n - 1):
            uv_prev = unit_vectors[i - 1]
            uv_next = unit_vectors[i]
            corner = points[i]
            normal_prev = normals[i - 1]
            normal_next = normals[i]

            P1 = corner.to_array() + self.tool_radius * normal_prev
            P2 = corner.to_array() + self.tool_radius * normal_next

            # 计算交点
            A = np.array([
                [uv_prev[0], -uv_next[0]],
                [uv_prev[1], -uv_next[1]]
            ])
            b = P2 - P1
            det = np.linalg.det(A)

            if abs(det) < 1e-10:
                continue

            try:
                t = np.linalg.solve(A, b)
            except np.linalg.LinAlgError:
                continue

            # 检查交点参数：如果参数为负且绝对值过大，说明交点在拐角反方向
            seg1_len = points[i].distance_to(points[i - 1])
            seg2_len = points[i + 1].distance_to(points[i])

            if t[0] < -seg1_len * 0.5 or t[1] < -seg2_len * 0.5:
                warnings.append(
                    f"拐角{i}({points[i].x:.1f},{points[i].y:.1f}): "
                    f"刀具半径{self.tool_radius}过大，可能导致干涉"
                )

        # 检查闭合路径的闭合拐角
        if n >= 3 and points[0].distance_to(points[-1]) < 1e-6:
            uv_last = unit_vectors[-1]
            uv_first = unit_vectors[0]
            corner = points[0]
            P1 = corner.to_array() + self.tool_radius * normals[-1]
            P2 = corner.to_array() + self.tool_radius * normals[0]
            A = np.array([
                [uv_last[0], -uv_first[0]],
                [uv_last[1], -uv_first[1]]
            ])
            b = P2 - P1
            det = np.linalg.det(A)
            if abs(det) > 1e-10:
                try:
                    t = np.linalg.solve(A, b)
                    seg1_len = points[0].distance_to(points[-2])
                    seg2_len = points[1].distance_to(points[0])
                    if t[0] < -seg1_len * 0.5 or t[1] < -seg2_len * 0.5:
                        warnings.append(
                            f"闭合拐角({points[0].x:.1f},{points[0].y:.1f}): "
                            f"刀具半径{self.tool_radius}过大，可能导致干涉"
                        )
                except np.linalg.LinAlgError:
                    pass

        # 对于闭合路径，检查刀具半径是否超过工件最小尺寸的一半
        if n >= 3 and points[0].distance_to(points[-1]) < 1e-6:
            xs = [p.x for p in points]
            ys = [p.y for p in points]
            x_range = max(xs) - min(xs)
            y_range = max(ys) - min(ys)
            min_dim = min(x_range, y_range)
            if min_dim > 0 and self.tool_radius > min_dim / 2:
                warnings.append(
                    f"刀具半径{self.tool_radius}超过工件最小尺寸({min_dim:.1f})的一半，"
                    f"补偿路径可能自交"
                )

        return warnings

    def _calculate_intersection(
        self,
        corner: Point2D,
        dir1: np.ndarray,
        dir2: np.ndarray,
        normal1: np.ndarray,
        normal2: np.ndarray,
        seg1_len: float = 0.0,
        seg2_len: float = 0.0
    ) -> np.ndarray:
        """
        计算两条偏移线段的交点（C刀补的核心计算）

        Args:
            corner: 拐角点
            dir1: 第一条线段方向向量
            dir2: 第二条线段方向向量
            normal1: 第一条线段法向量
            normal2: 第二条线段法向量
            seg1_len: 前一段长度（用于有效性检查）
            seg2_len: 后一段长度（用于有效性检查）

        Returns:
            交点坐标
        """
        P = corner.to_array()
        P1 = P + self.tool_radius * normal1
        P2 = P + self.tool_radius * normal2

        A = np.array([
            [dir1[0], -dir2[0]],
            [dir1[1], -dir2[1]]
        ])
        b = P2 - P1

        det = np.linalg.det(A)
        if abs(det) < 1e-10:
            return (P1 + P2) / 2

        try:
            t = np.linalg.solve(A, b)
            intersection = P1 + t[0] * dir1

            # 有效性检查：如果交点在拐角反方向过远处，截断到合理位置
            if seg1_len > 0 and t[0] < -seg1_len:
                # 交点在前一段反方向过远，使用P1作为回退
                intersection = P1
            elif seg2_len > 0 and t[1] < -seg2_len:
                # 交点在后一段反方向过远，使用P2作为回退
                intersection = P2

            return intersection
        except np.linalg.LinAlgError:
            return (P1 + P2) / 2

    def get_compensation_info(self) -> Dict[str, Any]:
        """
        获取补偿信息

        Returns:
            包含补偿参数的字典
        """
        return {
            "type": "C刀补",
            "direction": self.direction.value,
            "tool_radius": self.tool_radius,
            "normal_sign": self.normal_sign
        }


def calculate_c_compensation(
    points: List[Tuple[float, float]],
    tool_radius: float,
    direction: str = "G41"
) -> Tuple[List[Tuple[float, float]], List[str]]:
    """
    C刀补便捷函数

    Args:
        points: 轨迹点列表 [(x1, y1), (x2, y2), ...]
        tool_radius: 刀具半径（mm）
        direction: 刀补方向，"G41"（左刀补）或"G42"（右刀补）

    Returns:
        (补偿后的刀具中心轨迹, 警告信息列表)

    Example:
        >>> points = [(0, 0), (100, 0), (100, 50)]
        >>> compensated, warnings = calculate_c_compensation(points, 5.0, "G41")
    """
    if direction == "G41":
        comp_dir = CompensationDirection.G41
    else:
        comp_dir = CompensationDirection.G42

    compensator = CCompensation(tool_radius, comp_dir)
    return compensator.calculate_compensation(points)


def demo_c_compensation():
    """
    C刀补算法演示
    """
    print("=" * 60)
    print("C刀补算法演示（修正版）")
    print("=" * 60)

    import numpy as np

    # 测试1：矩形路径
    print("\n测试1：矩形路径")
    print("-" * 40)

    points = [(0, 0), (100, 0), (100, 50), (0, 50), (0, 0)]
    tool_radius = 5.0

    print(f"原始路径: {points}")
    print(f"刀具半径: {tool_radius}mm")

    result, warnings = calculate_c_compensation(points, tool_radius, "G41")
    print(f"\nG41左刀补结果 ({len(result)} 个点):")
    for i, (x, y) in enumerate(result):
        print(f"  点{i}: ({x:.2f}, {y:.2f})")

    if warnings:
        print("\n警告:")
        for w in warnings:
            print(f"  ! {w}")

    # 检查闭合性
    d = np.sqrt((result[-1][0]-result[0][0])**2 + (result[-1][1]-result[0][1])**2)
    print(f"\n闭合性检查: 首尾距离={d:.3f} {'(闭合)' if d < 0.01 else '(未闭合)'}")

    # 检查连续性
    print("\n连续性检查:")
    for i in range(1, len(result)):
        d = np.sqrt((result[i][0]-result[i-1][0])**2 + (result[i][1]-result[i-1][1])**2)
        if d >= 1.0:
            print(f"  点{i-1}→点{i}: 距离={d:.2f}")

    print("\n" + "=" * 60)
    print("演示完成")
    print("=" * 60)


if __name__ == "__main__":
    demo_c_compensation()
