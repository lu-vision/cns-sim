# B刀补算法实现文档

## 概述

B刀补（Basic Tool Compensation）是数控系统中常用的刀具补偿方式。B刀补的过渡方式是圆弧过渡：读一段算一段，在拐角处用圆弧连接偏移端点。与C刀补相比，B刀补尖角变圆角，不易过切。

B刀补的特点：
1. **读一段算一段**：逐段计算补偿路径
2. **圆弧过渡**：外角处用圆弧连接偏移端点
3. **尖角变圆角**：加工后拐角变成圆弧

## 数学原理

### 1. 法向量计算

对于二维向量 **v** = (vx, vy)：

- 左法向量：**n_left** = (-vy, vx) / |**v**|
- 右法向量：**n_right** = (vy, -vx) / |**v**|

**推导过程**：

设向量 **v** = (vx, vy)，其模为 |**v**| = √(vx² + vy²)

垂直于 **v** 的向量满足：**v** · **n** = 0

即：vx · nx + vy · ny = 0

解得：nx = -vy, ny = vx（左法向量）

或：nx = vy, ny = -vx（右法向量）

单位化后：
- 左法向量：**n_left** = (-vy, vx) / |**v**|
- 右法向量：**n_right** = (vy, -vx) / |**v**|

### 2. 直线段偏移

设原线段端点为 P1, P2，刀具半径为 r，法向量为 **n**：

偏移后线段：
- P1' = P1 + r × **n**
- P2' = P2 + r × **n**

**几何意义**：将线段沿法向量方向平移刀具半径的距离

### 3. 交点计算

两条偏移线段在拐角处相交，交点位置决定了刀具在拐角处的实际路径。

设原拐角点为 P，两条线段方向为 **d1**, **d2**，法向量为 **n1**, **n2**：

- 偏移线段1：P1 = P + r × **n1**，方向 **d1**
- 偏移线段2：P2 = P + r × **n2**，方向 **d2**

**参数方程**：
```
L1: P1 + t1 × d1
L2: P2 + t2 × d2
```

**联立方程**：
```
P1 + t1 × d1 = P2 + t2 × d2
```

**整理得**：
```
t1 × d1 - t2 × d2 = P2 - P1
```

**矩阵形式**：
```
[d1x  -d2x] [t1]   [P2x - P1x]
[d1y  -d2y] [t2] = [P2y - P1y]
```

**求解**：
```
A = [[d1x, -d2x], [d1y, -d2y]]
b = [P2x - P1x, P2y - P1y]

t = A⁻¹ × b
```

**交点坐标**：
```
P_intersection = P1 + t1 × d1
```

### 4. 拐角处理

B刀补的关键特性：在拐角处使用圆弧过渡。

**算法步骤**：
1. 计算第一条线段的偏移线段
2. 计算第二条线段的偏移线段
3. 判断内角/外角
4. 外角：以拐角为圆心、刀具半径为半径生成圆弧
5. 内角：计算偏移线交点

## 算法步骤

1. **预读下一程序段**
   - 读取当前程序段和下一程序段
   - 计算拐角位置

2. **计算线段向量和单位方向向量**
   ```
   v = P[i+1] - P[i]
   d = v / |v|
   ```

3. **计算法向量**
   ```
   n = (-dy, dx) × sign
   ```
   其中 sign 根据 G41/G42 确定

4. **偏移线段**
   ```
   P'_start = P_start + r × n
   P'_end = P_end + r × n
   ```

5. **判断内角/外角**
   ```
   使用叉积判断转弯方向
   ```

6. **外角圆弧过渡 / 内角交点计算**
   ```
   外角：以拐角为圆心、刀具半径为半径生成圆弧
   内角：解方程组求交点
   ```

## 代码结构

```python
class BCompensation:
    def __init__(self, tool_radius, direction)
    def calculate_compensation(self, points)
    def _calculate_b_compensation(self, points)
    def _calculate_intersection_point(...)
```

## 使用示例

```python
from core.b_compensation import BCompensation, CompensationDirection

# 创建补偿器
compensator = BCompensation(5.0, CompensationDirection.G41)

# 计算补偿路径
points = [(0, 0), (100, 0), (100, 50), (0, 50)]
result = compensator.calculate_compensation(points)

# 或者使用便捷函数
from core.b_compensation import calculate_b_compensation
result = calculate_b_compensation(points, 5.0, "G41")
```

## B刀补 vs C刀补

### 主要区别

| 特性 | B刀补 | C刀补 |
|------|-------|-------|
| 过渡方式 | 圆弧过渡 | 直线交点过渡 |
| 拐角形状 | 尖角变圆角 | 保持尖角 |
| 路径点数 | 较多（圆弧插补） | 较少 |
| 过切风险 | 不易过切 | 内轮廓易过切 |
| 过切预报 | 不可预报 | 可预报 |

### 适用场景

**B刀补适用场景**：
- 不易过切，安全性高
- 需要平滑的刀具路径
- 尖角允许变圆角的场合

**C刀补适用场景**：
- 需要保持尖角形状
- 需要过切预报功能
- 外轮廓加工

### 数学对比

**B刀补拐角（圆弧过渡）**：
```
P1 -------- P_arc_start
              \
               \
                P_arc_end -------- P2
              （圆弧过渡）
```

**C刀补拐角（直线交点）**：
```
P1 -------- P_intersection -------- P2
              （直线连接）
```

## 测试

运行测试脚本：

```bash
python test_b_compensation.py
```

测试内容包括：
1. 基本直线补偿
2. 矩形路径补偿
3. L形路径补偿
4. B刀补 vs C刀补 对比
5. 数学性质验证
6. 边界情况处理

## 可视化

运行可视化脚本：

```bash
python visualize_b_vs_c.py
```

生成的可视化图片：
- b_vs_c_l_shape_separate.png - L形路径对比（分图）
- b_vs_c_l_shape_combined.png - L形路径对比（合图）
- b_vs_c_rectangle_separate.png - 矩形路径对比（分图）
- b_vs_c_rectangle_combined.png - 矩形路径对比（合图）
- b_vs_c_complex_separate.png - 复杂路径对比（分图）
- b_vs_c_complex_combined.png - 复杂路径对比（合图）
- b_vs_c_radii_comparison.png - 不同刀具半径对比
- b_vs_c_corner_analysis.png - 拐角处详细分析
- b_vs_c_path_analysis.png - 路径长度和点数分析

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
4. 《现代数控原理及系统》，国防工业出版社