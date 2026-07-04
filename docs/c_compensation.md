# C刀补算法实现文档

## 概述

C刀补（直线交点过渡刀具补偿）是数控系统中常用的刀具补偿方式。C刀补的过渡方式是直线交点过渡：读两段算两段，同时计算相邻两段的交点。与B刀补相比，C刀补保持尖角形状，可预报过切，但内轮廓易过切。

## 数学原理

### 1. 法向量计算

对于二维向量 **v** = (vx, vy)：

- 左法向量：**n_left** = (-vy, vx) / |**v**|
- 右法向量：**n_right** = (vy, -vx) / |**v**|

### 2. 直线段偏移

设原线段端点为 P1, P2，刀具半径为 r，法向量为 **n**：

偏移后线段：P' = P + r × **n**

### 3. 交点计算

两条偏移线段在拐角处相交，交点位置决定了刀具在拐角处的实际路径。

设原拐角点为 P，两条线段方向为 **d1**, **d2**，法向量为 **n1**, **n2**：

- 偏移线段1：P1 = P + r × **n1**，方向 **d1**
- 偏移线段2：P2 = P + r × **n2**，方向 **d2**

联立方程求解：
```
P1 + t1 × **d1** = P2 + t2 × **d2**
```

### 4. 直线交点过渡

C刀补的关键特性：所有拐角统一使用直线交点过渡。

联立方程求解交点：
- 偏移线段1：P1 + t1 × **d1**
- 偏移线段2：P2 + t2 × **d2**
- 求解 t1, t2 得到交点坐标

## 算法步骤

1. **计算线段向量和单位方向向量**
   ```
   v = P[i+1] - P[i]
   d = v / |v|
   ```

2. **计算法向量**
   ```
   n = (-dy, dx) × sign
   ```
   其中 sign 根据 G41/G42 确定

3. **偏移线段**
   ```
   P'_start = P_start + r × n
   P'_end = P_end + r × n
   ```

4. **计算交点（所有拐角统一处理）**
   ```
   解方程组：P1 + t1 × d1 = P2 + t2 × d2
   ```
   所有拐角不分内角外角，一律用交点连接

## 代码结构

```python
class CCompensation:
    def __init__(self, tool_radius, direction)
    def calculate_compensation(self, points)
    def _calculate_c_compensation(self, points)
    def _calculate_intersection(...)  # 交点计算（核心）
    def _check_interference(...)      # 干涉检测
```

## 使用示例

```python
from core.c_compensation import CCompensation, CompensationDirection

# 创建补偿器
compensator = CCompensation(5.0, CompensationDirection.G41)

# 计算补偿路径
points = [(0, 0), (100, 0), (100, 50), (0, 50)]
result = compensator.calculate_compensation(points)

# 或者使用便捷函数
from core.c_compensation import calculate_c_compensation
result, warnings = calculate_c_compensation(points, 5.0, "G41")
if warnings:
    print("警告:", warnings)
```

## G41与G42的区别

- **G41（左刀补）**：刀具在工件左侧，使用左法向量偏移
- **G42（右刀补）**：刀具在工件右侧，使用右法向量偏移

## 测试

运行测试脚本：

```bash
python test_c_compensation.py
```

测试内容包括：
1. 基本直线补偿
2. 矩形路径补偿
3. L形路径补偿
4. 不同刀具半径对比
5. G41与G42对比
6. 数学性质验证
7. 边界情况处理

## 应用场景

1. **数控铣削**：轮廓加工时的刀具补偿
2. **数控车削**：外圆、内孔加工时的刀具补偿
3. **线切割**：电极丝半径补偿
4. **激光切割**：光斑半径补偿

## 注意事项

1. 刀具半径必须大于0
2. 路径点至少需要2个
3. 拐角角度不能太小（避免干涉）
4. 实际加工时需考虑刀具切削刃长度

## 参考文献

1. 《数控技术》，机械工业出版社
2. 《数控编程与操作》，高等教育出版社
3. ISO 6983 G代码标准