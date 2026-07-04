# 数控刀具补偿仿真系统

## 功能特性

- 支持B刀补和C刀补两种补偿方式
- 支持G41（左刀补）和G42（右刀补）方向选择
- 实时动画显示刀具运动轨迹
- 深色科技感界面设计
- 支持G代码输入和编辑

## 环境要求

- Python 3.7+
- Conda 环境管理

## 安装步骤

1. 创建并激活conda环境：

```bash
conda create -n cnc-sim python=3.9
conda activate cnc-sim
```

2. 安装依赖包：

```bash
pip install -r requirements.txt
```

3. 如果遇到PyQt5安装问题，可以尝试：

```bash
conda install pyqt
```

## 运行程序

```bash
python main.py
```

## 使用说明

1. **G代码输入**：在左侧文本框中输入G代码，每行一个命令
2. **刀具参数**：设置刀具半径（默认5mm）
3. **刀补类型**：选择B刀补或C刀补
4. **刀补方向**：选择G41（左刀补）或G42（右刀补）
5. **控制按钮**：
   - 开始仿真：开始动画演示
   - 暂停/继续：暂停或继续仿真
   - 清空：清空所有输入和图形

## G代码格式示例

```
G01 X50 Y0
G01 X50 Y50
G01 X0 Y50
G01 X0 Y0
```

支持命令：
- G00：快速定位
- G01：直线插补
- G02：顺时针圆弧插补
- G03：逆时针圆弧插补

## 文件结构

```
├── main.py                    # 主程序入口
├── requirements.txt           # 依赖包列表
├── ui/
│   ├── __init__.py
│   └── main_window.py         # 主窗口界面
├── core/
│   ├── __init__.py
│   ├── tool_compensation.py   # 刀具补偿算法（基础版）
│   ├── b_compensation.py      # B刀补算法（详细实现）
│   └── c_compensation.py      # C刀补算法（详细实现）
├── utils/
│   ├── __init__.py
│   └── gcode_parser.py        # G代码解析器
├── examples/
│   ├── test_square.gcode      # 示例G代码文件
│   └── test_gcode_commands.gcode  # G代码命令测试
├── docs/
│   ├── gcode_parser.md        # G代码解析器文档
│   ├── b_compensation.md      # B刀补算法文档（含数学推导）
│   └── c_compensation.md      # C刀补算法文档
├── test_gcode_parser.py       # G代码解析器测试
├── test_b_compensation.py     # B刀补算法测试
├── test_c_compensation.py     # C刀补算法测试
├── visualize_c_compensation.py  # C刀补可视化
└── visualize_b_vs_c.py        # B刀补 vs C刀补 对比可视化
```

## 技术说明

### B刀补（Basic Tool Compensation）

**特点**：
- 读一段算一段，逐段计算补偿路径
- 过渡方式：**圆弧过渡**（外角用圆弧连接）
- 尖角变圆角，加工后拐角变成圆弧
- 路径点数较多（含圆弧插补点）

**数学原理**：
1. 法向量计算：对于向量 (vx, vy)
   - 左法向量：(-vy, vx)
   - 右法向量：(vy, -vx)

2. 直线偏移：沿法向量方向偏移刀具半径

3. 外角圆弧过渡：以拐角为圆心、刀具半径为半径生成圆弧

4. 内角处理：计算偏移线交点

**适用场景**：
- 不易过切，安全性高
- 需要平滑的刀具路径
- 尖角允许变圆角的场合

### C刀补（Compensation with line intersection）

**特点**：
- 读两段算两段，同时计算相邻两段
- 过渡方式：**直线交点过渡**（所有拐角用交点连接）
- 保持尖角，加工后拐角保持原始形状
- 可预报过切，但内轮廓易过切
- 路径点数较少

**数学原理**：
1. 法向量计算：与B刀补相同

2. 直线偏移：与B刀补相同

3. 交点计算：联立两条偏移线方程求解交点

4. 所有拐角统一处理：不分内角外角，一律用交点

**适用场景**：
- 需要保持尖角形状
- 需要过切预报功能
- 外轮廓加工

### B刀补 vs C刀补 对比

| 特性 | B刀补 | C刀补 |
|------|-------|-------|
| 过渡方式 | 圆弧过渡 | 直线交点过渡 |
| 拐角形状 | 尖角变圆角 | 保持尖角 |
| 路径点数 | 较多（圆弧插补） | 较少 |
| 过切风险 | 不易过切 | 内轮廓易过切 |
| 过切预报 | 不可预报 | 可预报 |

## 测试

### 运行G代码解析器测试

```bash
python test_gcode_parser.py
```

### 运行B刀补算法测试

```bash
python test_b_compensation.py
```

### 运行C刀补算法测试

```bash
python test_c_compensation.py
```

### 运行可视化演示

```bash
# C刀补可视化
python visualize_c_compensation.py

# B刀补 vs C刀补 对比可视化
python visualize_b_vs_c.py
```

生成的可视化图片：

**C刀补图片**：
- c_compensation_rectangle_g41.png - 矩形路径G41左刀补
- c_compensation_rectangle_g42.png - 矩形路径G42右刀补
- c_compensation_l_shape_g41.png - L形路径G41左刀补
- c_compensation_l_shape_g42.png - L形路径G42右刀补
- c_compensation_complex.png - 复杂路径C刀补
- c_compensation_radii_comparison.png - 不同刀具半径对比
- c_compensation_g41_vs_g42.png - G41与G42对比

**B刀补 vs C刀补 对比图片**：
- b_vs_c_l_shape_separate.png - L形路径对比（分图）
- b_vs_c_l_shape_combined.png - L形路径对比（合图）
- b_vs_c_rectangle_separate.png - 矩形路径对比（分图）
- b_vs_c_rectangle_combined.png - 矩形路径对比（合图）
- b_vs_c_complex_separate.png - 复杂路径对比（分图）
- b_vs_c_complex_combined.png - 复杂路径对比（合图）
- b_vs_c_radii_comparison.png - 不同刀具半径对比
- b_vs_c_corner_analysis.png - 拐角处详细分析
- b_vs_c_path_analysis.png - 路径长度和点数分析

## C刀补算法说明

### 数学原理

1. **法向量计算**：对于向量 (vx, vy)
   - 左法向量：(-vy, vx)
   - 右法向量：(vy, -vx)

2. **直线偏移**：沿法向量方向偏移刀具半径

3. **拐角处理**：所有拐角统一使用偏移线交点连接（直线交点过渡）

### 算法特点

- **保持尖角**：加工后拐角保持原始形状
- **可预报过切**：能提前发现过切风险
- **读两段算两段**：同时预读相邻两段来计算拐角

## 注意事项

- 输入的G代码必须符合标准格式
- 刀具半径必须为正数
- 建议先使用示例文件测试程序功能
- 拐角角度不能太小（避免干涉）

## UI功能说明

### 刀补模式选择

在UI中可以选择三种模式：

1. **B刀补**：使用B刀补算法，拐角处圆弧过渡（尖角变圆角）
2. **C刀补**：使用C刀补算法，拐角处直线交点过渡（保持尖角）
3. **B/C对比**：同时显示B刀补和C刀补结果，便于对比

### 对比模式

选择"B/C对比"模式时：
- 红色虚线：B刀补轨迹
- 绿色虚线：C刀补轨迹
- 红色圆点：B刀补位置
- 绿色圆点：C刀补位置

### 动画仿真功能

#### 速度控制
- 通过滑块调节动画速度（10ms-500ms），拖动滑块可实时调速
- 默认速度：150ms
- 速度说明：
  - 10ms：非常快，适合快速预览
  - 150ms：默认速度，可清晰观察刀具移动轨迹
  - 300ms：较慢，适合详细分析
  - 500ms：非常慢，适合教学演示

#### 进度显示
- 进度条：百分比显示
- 进度标签：当前点/总点数

#### 刀具显示
- 圆形标记：刀具位置
- 虚线圆：刀具半径
- 不同颜色区分不同刀补类型

#### 操作说明
- 开始仿真：启动动画
- 暂停/继续：暂停或继续仿真
- 清空：重置所有状态

### 测试动画功能

```bash
python test_animation.py
```

### 启动程序

```bash
python main.py
```