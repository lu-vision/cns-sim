# G代码解析器

## 功能说明

支持解析以下G代码命令：
- **G00**: 快速定位
- **G01**: 直线插补
- **G40**: 取消刀具补偿
- **G41**: 左刀具补偿
- **G42**: 右刀具补偿

## 使用方法

### 1. 基本使用

```python
from utils.gcode_parser import GCodeParser

# 创建解析器
parser = GCodeParser()

# 解析G代码
gcode_text = """
G00 X0 Y0
G01 X50 Y0
G01 X50 Y50
G01 X0 Y50
"""

commands = parser.parse(gcode_text)

# 获取JSON格式输出
print(parser.to_json())
```

### 2. 输出格式

解析结果为JSON数组，每个元素包含：

```json
[
  {
    "cmd": "G01",
    "line": 1,
    "x": 50.0,
    "y": 0.0
  }
]
```

字段说明：
- `cmd`: G代码命令（G00, G01, G40, G41, G42）
- `line`: 原始行号
- `x`: X坐标（可选）
- `y`: Y坐标（可选）

### 3. 便捷函数

```python
from utils.gcode_parser import parse_gcode

# 直接获取字典列表
result = parse_gcode("G01 X50 Y0\nG01 X50 Y50")
```

### 4. 获取刀具路径

```python
parser = GCodeParser()
parser.parse(gcode_text)

# 获取路径点序列（仅G00和G01命令）
toolpath = parser.get_toolpath()
# [(0, 0), (50.0, 0.0), (50.0, 50.0), ...]
```

### 5. 错误处理

```python
parser = GCodeParser()
commands = parser.parse(gcode_text)

# 检查错误
if parser.errors:
    for error in parser.errors:
        print(error)
```

## 测试

运行测试脚本：

```bash
python test_gcode_parser.py
```

## 支持的输入格式

- 支持注释：以 `;` 或 `(...)` 开头
- 支持行号：如 `N100 G01 X50 Y0`
- 支持正负数：`X-10`, `Y+5`
- 支持小数：`X50.5`, `Y100.123`

## 示例

### 矩形轮廓加工

```gcode
G00 X0 Y0
G41 X5 Y5
G01 X100 Y0
G01 X100 Y50
G01 X0 Y50
G01 X0 Y0
G40 X-5 Y-5
```

### 输出结果

```json
[
  {"cmd": "G00", "line": 1, "x": 0.0, "y": 0.0},
  {"cmd": "G41", "line": 2, "x": 5.0, "y": 5.0},
  {"cmd": "G01", "line": 3, "x": 100.0, "y": 0.0},
  {"cmd": "G01", "line": 4, "x": 100.0, "y": 50.0},
  {"cmd": "G01", "line": 5, "x": 0.0, "y": 50.0},
  {"cmd": "G01", "line": 6, "x": 0.0, "y": 0.0},
  {"cmd": "G40", "line": 7, "x": -5.0, "y": -5.0}
]
```