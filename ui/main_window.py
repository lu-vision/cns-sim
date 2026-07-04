import sys
import os
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTextEdit, QLabel, QComboBox, QPushButton, QSplitter, QGroupBox,
                             QFormLayout, QLineEdit, QFrame, QMessageBox, QSlider, QProgressBar,
                             QFileDialog, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
                             QCheckBox, QSpinBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.font_manager

from utils.gcode_parser import GCodeParser
from core.b_compensation import calculate_b_compensation
from core.c_compensation import calculate_c_compensation


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self.fig.set_facecolor('#1e1e1e')
        self.axes.set_facecolor('#1e1e1e')
        self.axes.tick_params(colors='white')
        self.axes.xaxis.label.set_color('white')
        self.axes.yaxis.label.set_color('white')
        self.axes.title.set_color('white')
        for spine in self.axes.spines.values():
            spine.set_color('#444444')

        # 设置中文字体
        self.font_prop = matplotlib.font_manager.FontProperties(family='SimHei')
        self.axes.set_xlabel('X', color='white', fontproperties=self.font_prop)
        self.axes.set_ylabel('Y', color='white', fontproperties=self.font_prop)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("数控刀具补偿仿真系统")
        self.setGeometry(100, 100, 1400, 900)

        # 仿真状态
        self.is_simulating = False
        self.is_paused = False
        self.simulation_timer = QTimer()
        self.simulation_timer.timeout.connect(self.update_simulation)
        self.current_point_index = 0
        self.max_simulation_steps = 0
        self.original_path = []
        self.compensated_path = []

        # 对比显示状态
        self.show_comparison = False
        self.compensated_path_b = None
        self.compensated_path_c = None

        self.setup_ui()
        self.apply_dark_theme()

    @staticmethod
    def calculate_simulation_steps(*paths):
        """按最长可见路径确定动画步数，避免圆弧插补点被跳过。"""
        lengths = [len(path) for path in paths if path]
        return max(lengths) if lengths else 0

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # 左侧控制面板（使用Tab组织）
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # 使用Tab控件组织功能
        tab_widget = QTabWidget()

        # Tab1: G代码输入
        input_tab = QWidget()
        input_layout = QVBoxLayout(input_tab)

        # G代码输入组
        gcode_group = QGroupBox("G代码输入")
        gcode_layout = QVBoxLayout()

        # 文件操作按钮
        file_btn_layout = QHBoxLayout()
        self.load_btn = QPushButton("加载文件")
        self.save_btn = QPushButton("保存文件")
        self.load_btn.clicked.connect(self.load_gcode_file)
        self.save_btn.clicked.connect(self.save_gcode_file)
        file_btn_layout.addWidget(self.load_btn)
        file_btn_layout.addWidget(self.save_btn)
        gcode_layout.addLayout(file_btn_layout)

        self.gcode_input = QTextEdit()
        self.gcode_input.setPlaceholderText("每行输入一个G代码命令，例如：\nG01 X50 Y0\nG01 X50 Y50\nG01 X0 Y50\nG01 X0 Y0")
        self.gcode_input.setFont(QFont("Consolas", 10))
        gcode_layout.addWidget(self.gcode_input)
        gcode_group.setLayout(gcode_layout)
        input_layout.addWidget(gcode_group)

        # 预设形状组
        preset_group = QGroupBox("预设形状")
        preset_layout = QVBoxLayout()

        # 基本形状按钮
        basic_shape_layout = QHBoxLayout()
        self.rect_btn = QPushButton("矩形")
        self.lshape_btn = QPushButton("L形")
        self.triangle_btn = QPushButton("三角形")
        self.circle_btn = QPushButton("圆形")

        self.rect_btn.clicked.connect(lambda: self.load_preset("rectangle"))
        self.lshape_btn.clicked.connect(lambda: self.load_preset("lshape"))
        self.triangle_btn.clicked.connect(lambda: self.load_preset("triangle"))
        self.circle_btn.clicked.connect(lambda: self.load_preset("circle"))

        basic_shape_layout.addWidget(self.rect_btn)
        basic_shape_layout.addWidget(self.lshape_btn)
        basic_shape_layout.addWidget(self.triangle_btn)
        basic_shape_layout.addWidget(self.circle_btn)
        preset_layout.addLayout(basic_shape_layout)

        # 复杂形状按钮
        complex_shape_layout = QHBoxLayout()
        self.tshape_btn = QPushButton("T形")
        self.cross_btn = QPushButton("十字")
        self.star_btn = QPushButton("星形")
        self.zigzag_btn = QPushButton("Z字形")

        self.tshape_btn.clicked.connect(lambda: self.load_preset("tshape"))
        self.cross_btn.clicked.connect(lambda: self.load_preset("cross"))
        self.star_btn.clicked.connect(lambda: self.load_preset("star"))
        self.zigzag_btn.clicked.connect(lambda: self.load_preset("zigzag"))

        complex_shape_layout.addWidget(self.tshape_btn)
        complex_shape_layout.addWidget(self.cross_btn)
        complex_shape_layout.addWidget(self.star_btn)
        complex_shape_layout.addWidget(self.zigzag_btn)
        preset_layout.addLayout(complex_shape_layout)

        # 尺寸控制
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("尺寸:"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(10, 500)
        self.size_spin.setValue(100)
        self.size_spin.setSuffix(" mm")
        size_layout.addWidget(self.size_spin)
        preset_layout.addLayout(size_layout)

        preset_group.setLayout(preset_layout)
        input_layout.addWidget(preset_group)

        tab_widget.addTab(input_tab, "G代码输入")

        # Tab2: 刀具参数
        param_tab = QWidget()
        param_layout = QVBoxLayout(param_tab)

        # 刀具参数组
        tool_group = QGroupBox("刀具参数")
        tool_layout = QFormLayout()

        self.tool_radius_input = QLineEdit()
        self.tool_radius_input.setPlaceholderText("输入刀具半径")
        self.tool_radius_input.setText("5")
        tool_layout.addRow("刀具半径 (mm):", self.tool_radius_input)

        tool_group.setLayout(tool_layout)
        param_layout.addWidget(tool_group)

        # 刀补类型选择组
        comp_group = QGroupBox("刀补类型")
        comp_layout = QVBoxLayout()

        self.comp_type_combo = QComboBox()
        self.comp_type_combo.addItems(["B刀补", "C刀补", "B/C对比"])
        comp_layout.addWidget(QLabel("刀补方式:"))
        comp_layout.addWidget(self.comp_type_combo)

        self.comp_direction_combo = QComboBox()
        self.comp_direction_combo.addItems(["G41 左刀补", "G42 右刀补"])
        comp_layout.addWidget(QLabel("刀补方向:"))
        comp_layout.addWidget(self.comp_direction_combo)

        comp_group.setLayout(comp_layout)
        param_layout.addWidget(comp_group)

        # 动画控制组
        speed_group = QGroupBox("动画控制")
        speed_layout = QVBoxLayout()

        # 速度滑块
        speed_label_layout = QHBoxLayout()
        speed_label_layout.addWidget(QLabel("动画速度:"))
        self.speed_value_label = QLabel("150ms")
        speed_label_layout.addWidget(self.speed_value_label)
        speed_layout.addLayout(speed_label_layout)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setMinimum(10)
        self.speed_slider.setMaximum(500)
        self.speed_slider.setValue(150)
        self.speed_slider.setTickPosition(QSlider.TicksBelow)
        self.speed_slider.setTickInterval(50)
        self.speed_slider.valueChanged.connect(self.update_speed)
        self.speed_slider.setToolTip("拖动调节仿真速度：10ms(快) ~ 500ms(慢)")
        speed_layout.addWidget(self.speed_slider)

        # 显示选项
        self.show_tool_circle_cb = QCheckBox("显示刀具圆")
        self.show_tool_circle_cb.setChecked(True)
        speed_layout.addWidget(self.show_tool_circle_cb)

        self.show_grid_cb = QCheckBox("显示网格")
        self.show_grid_cb.setChecked(True)
        speed_layout.addWidget(self.show_grid_cb)

        speed_group.setLayout(speed_layout)
        param_layout.addWidget(speed_group)

        tab_widget.addTab(param_tab, "参数设置")

        # Tab3: 分析结果
        analysis_tab = QWidget()
        analysis_layout = QVBoxLayout(analysis_tab)

        # 路径分析表
        self.analysis_table = QTableWidget()
        self.analysis_table.setColumnCount(3)
        self.analysis_table.setHorizontalHeaderLabels(["指标", "B刀补", "C刀补"])
        self.analysis_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        analysis_layout.addWidget(self.analysis_table)

        # 补偿信息显示
        info_group = QGroupBox("补偿信息")
        info_layout = QVBoxLayout()
        self.info_label = QLabel("等待仿真开始...")
        self.info_label.setWordWrap(True)
        info_layout.addWidget(self.info_label)
        info_group.setLayout(info_layout)
        analysis_layout.addWidget(info_group)

        tab_widget.addTab(analysis_tab, "分析结果")

        left_layout.addWidget(tab_widget)

        # 进度条
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("进度:"))
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)
        self.progress_label = QLabel("0/0")
        progress_layout.addWidget(self.progress_label)
        left_layout.addLayout(progress_layout)

        # 按钮组
        button_layout = QHBoxLayout()
        self.start_btn = QPushButton("开始仿真")
        self.clear_btn = QPushButton("清空")
        self.pause_btn = QPushButton("暂停")

        self.start_btn.clicked.connect(self.start_simulation)
        self.clear_btn.clicked.connect(self.clear_all)
        self.pause_btn.clicked.connect(self.pause_simulation)

        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.clear_btn)
        button_layout.addWidget(self.pause_btn)
        left_layout.addLayout(button_layout)

        left_panel.setFixedWidth(350)

        # 右侧图形显示区域
        self.canvas = MplCanvas(self, width=8, height=6, dpi=100)

        # 使用分割器
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(self.canvas)
        splitter.setSizes([350, 1050])

        main_layout.addWidget(splitter)

        # 初始化图形
        self.init_plot()

    def init_plot(self):
        self.canvas.axes.clear()
        self.canvas.axes.set_xlabel('X', color='white', fontproperties=self.canvas.font_prop)
        self.canvas.axes.set_ylabel('Y', color='white', fontproperties=self.canvas.font_prop)
        self.canvas.axes.set_title('刀具补偿轨迹仿真', color='white', fontsize=14, fontproperties=self.canvas.font_prop)
        if self.show_grid_cb.isChecked():
            self.canvas.axes.grid(True, color='#444444', linestyle='--', alpha=0.5)
        self.canvas.axes.set_aspect('equal')
        self.canvas.draw()

    def apply_dark_theme(self):
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.Window, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.WindowText, Qt.white)
        dark_palette.setColor(QPalette.Base, QColor(25, 25, 25))
        dark_palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ToolTipBase, Qt.white)
        dark_palette.setColor(QPalette.ToolTipText, Qt.white)
        dark_palette.setColor(QPalette.Text, Qt.white)
        dark_palette.setColor(QPalette.Button, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ButtonText, Qt.white)
        dark_palette.setColor(QPalette.BrightText, Qt.red)
        dark_palette.setColor(QPalette.Link, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.HighlightedText, Qt.black)

        QApplication.setPalette(dark_palette)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #353535;
            }
            QGroupBox {
                border: 1px solid #555555;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
                color: white;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QTextEdit, QLineEdit, QComboBox, QSpinBox {
                background-color: #1e1e1e;
                color: white;
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 5px;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1a8cff;
            }
            QPushButton:pressed {
                background-color: #005fa3;
            }
            QLabel {
                color: white;
            }
            QTabWidget::pane {
                border: 1px solid #555555;
                background-color: #353535;
            }
            QTabBar::tab {
                background-color: #252525;
                color: white;
                padding: 8px 16px;
                border: 1px solid #555555;
            }
            QTabBar::tab:selected {
                background-color: #0078d7;
            }
            QTableWidget {
                background-color: #1e1e1e;
                color: white;
                border: 1px solid #555555;
            }
            QHeaderView::section {
                background-color: #252525;
                color: white;
                border: 1px solid #555555;
            }
            QCheckBox {
                color: white;
            }
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 3px;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #0078d7;
            }
        """)

    def load_preset(self, shape_type):
        """加载预设形状"""
        size = self.size_spin.value()
        gcode = ""

        if shape_type == "rectangle":
            gcode = f"""G01 X{size} Y0
G01 X{size} Y{size//2}
G01 X0 Y{size//2}
G01 X0 Y0"""

        elif shape_type == "lshape":
            gcode = f"""G01 X{size} Y0
G01 X{size} Y{size//2}
G01 X{size//2} Y{size//2}
G01 X{size//2} Y{size}
G01 X0 Y{size}
G01 X0 Y0"""

        elif shape_type == "triangle":
            gcode = f"""G01 X{size} Y0
G01 X{size//2} Y{size}
G01 X0 Y0"""

        elif shape_type == "circle":
            # 用16边形近似圆
            n = 16
            r = size // 2
            cx, cy = r, r
            lines = []
            for i in range(1, n + 1):
                angle = 2 * np.pi * i / n
                x = cx + r * np.cos(angle)
                y = cy + r * np.sin(angle)
                lines.append(f"G01 X{x:.1f} Y{y:.1f}")
            gcode = "\n".join(lines)

        elif shape_type == "tshape":
            w = size
            h = size // 2
            tw = size // 3
            gcode = f"""G01 X{w} Y0
G01 X{w} Y{h//2}
G01 X{w//2+tw//2} Y{h//2}
G01 X{w//2+tw//2} Y{h}
G01 X{w//2-tw//2} Y{h}
G01 X{w//2-tw//2} Y{h//2}
G01 X0 Y{h//2}
G01 X0 Y0"""

        elif shape_type == "cross":
            w = size
            t = size // 3
            gcode = f"""G01 X{w} Y0
G01 X{w} Y{t}
G01 X{w//2+t//2} Y{t}
G01 X{w//2+t//2} Y{w}
G01 X{w//2-t//2} Y{w}
G01 X{w//2-t//2} Y{t}
G01 X0 Y{t}
G01 X0 Y0"""

        elif shape_type == "star":
            # 五角星
            r_outer = size // 2
            r_inner = size // 5
            cx, cy = r_outer, r_outer
            lines = []
            for i in range(5):
                angle_outer = 2 * np.pi * i / 5 - np.pi / 2
                angle_inner = 2 * np.pi * (i + 0.5) / 5 - np.pi / 2
                x1 = cx + r_outer * np.cos(angle_outer)
                y1 = cy + r_outer * np.sin(angle_outer)
                x2 = cx + r_inner * np.cos(angle_inner)
                y2 = cy + r_inner * np.sin(angle_inner)
                lines.append(f"G01 X{x1:.1f} Y{y1:.1f}")
                lines.append(f"G01 X{x2:.1f} Y{y2:.1f}")
            # 闭合到起点
            lines.append(lines[0].replace("G01", "G01"))
            gcode = "\n".join(lines)

        elif shape_type == "zigzag":
            w = size
            h = size // 4
            n = 4
            lines = []
            for i in range(n):
                x = w if i % 2 == 0 else 0
                lines.append(f"G01 X{x} Y{(i+1)*h}")
            lines.append(f"G01 X0 Y0")
            gcode = "\n".join(lines)

        self.gcode_input.setPlainText(gcode)

    def load_gcode_file(self):
        """加载G代码文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "加载G代码文件", "", "G代码文件 (*.gcode *.nc *.txt);;所有文件 (*)"
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.gcode_input.setPlainText(content)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"加载文件失败: {str(e)}")

    def save_gcode_file(self):
        """保存G代码文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存G代码文件", "", "G代码文件 (*.gcode);;文本文件 (*.txt);;所有文件 (*)"
        )
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.gcode_input.toPlainText())
                QMessageBox.information(self, "成功", "文件保存成功!")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存文件失败: {str(e)}")

    def start_simulation(self):
        """开始仿真"""
        if self.is_simulating:
            return

        # 获取输入
        gcode_text = self.gcode_input.toPlainText()
        if not gcode_text.strip():
            QMessageBox.warning(self, "警告", "请输入G代码")
            return

        try:
            tool_radius = float(self.tool_radius_input.text())
            if tool_radius <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "警告", "请输入有效的刀具半径（正数）")
            return

        # 解析G代码
        parser = GCodeParser()
        commands = parser.parse(gcode_text)

        if parser.errors:
            QMessageBox.warning(self, "G代码解析错误", "\n".join(parser.errors))
            return

        if not commands:
            QMessageBox.warning(self, "警告", "未找到有效的G代码命令")
            return

        # 获取刀补参数
        comp_type = self.comp_type_combo.currentText()
        direction = "G41" if self.comp_direction_combo.currentText().startswith("G41") else "G42"

        # 计算路径
        self.original_path = parser.get_toolpath()

        if len(self.original_path) < 2:
            QMessageBox.warning(self, "警告", "路径点数不足，至少需要2个点")
            return

        # 计算刀具补偿
        self.show_comparison = (comp_type == "B/C对比")
        all_warnings = []

        if comp_type == "B刀补":
            self.compensated_path, b_warnings = calculate_b_compensation(self.original_path, tool_radius, direction)
            all_warnings.extend(b_warnings)
            self.compensated_path_b = None
            self.compensated_path_c = None
        elif comp_type == "C刀补":
            self.compensated_path, c_warnings = calculate_c_compensation(self.original_path, tool_radius, direction)
            all_warnings.extend(c_warnings)
            self.compensated_path_b = None
            self.compensated_path_c = None
        else:  # B/C对比
            self.compensated_path_b, b_warnings = calculate_b_compensation(self.original_path, tool_radius, direction)
            self.compensated_path_c, c_warnings = calculate_c_compensation(self.original_path, tool_radius, direction)
            all_warnings.extend(b_warnings)
            all_warnings.extend(c_warnings)
            self.compensated_path = self.compensated_path_b

        # 显示干涉警告
        if all_warnings:
            QMessageBox.warning(self, "干涉警告", "\n".join(all_warnings))

        # 更新分析结果
        self.update_analysis(tool_radius, direction)

        # 开始动画
        self.current_point_index = 0
        self.max_simulation_steps = self.calculate_simulation_steps(
            self.original_path,
            self.compensated_path,
            self.compensated_path_b,
            self.compensated_path_c
        )
        self.is_simulating = True
        self.is_paused = False
        self.pause_btn.setText("暂停")
        self.start_btn.setEnabled(False)

        # 重置进度条
        self.progress_bar.setValue(0)
        self.progress_label.setText(f"0/{self.max_simulation_steps}")

        # 初始化绘图
        self.init_plot()
        self.draw_base_paths()

        # 启动定时器
        self.simulation_timer.start(self.speed_slider.value())

    def update_analysis(self, tool_radius, direction):
        """更新分析结果"""
        # 计算路径长度
        def calc_path_length(path):
            length = 0
            for i in range(1, len(path)):
                dx = path[i][0] - path[i-1][0]
                dy = path[i][1] - path[i-1][1]
                length += np.sqrt(dx**2 + dy**2)
            return length

        orig_length = calc_path_length(self.original_path)

        # 更新表格
        self.analysis_table.setRowCount(5)

        # 根据模式设置表头
        if self.show_comparison and self.compensated_path_b and self.compensated_path_c:
            self.analysis_table.setHorizontalHeaderLabels(["指标", "B刀补", "C刀补"])
            # 对比模式：列1=B刀补，列2=C刀补
            self.analysis_table.setItem(0, 0, QTableWidgetItem("补偿后点数"))
            self.analysis_table.setItem(0, 1, QTableWidgetItem(str(len(self.compensated_path_b))))
            self.analysis_table.setItem(0, 2, QTableWidgetItem(str(len(self.compensated_path_c))))

            self.analysis_table.setItem(1, 0, QTableWidgetItem("补偿后长度"))
            b_length = calc_path_length(self.compensated_path_b)
            c_length = calc_path_length(self.compensated_path_c)
            self.analysis_table.setItem(1, 1, QTableWidgetItem(f"{b_length:.2f} mm"))
            self.analysis_table.setItem(1, 2, QTableWidgetItem(f"{c_length:.2f} mm"))

            self.analysis_table.setItem(2, 0, QTableWidgetItem("原始路径长度"))
            self.analysis_table.setItem(2, 1, QTableWidgetItem(f"{orig_length:.2f} mm"))
            self.analysis_table.setItem(2, 2, QTableWidgetItem(f"{orig_length:.2f} mm"))

            self.analysis_table.setItem(3, 0, QTableWidgetItem("刀具半径"))
            self.analysis_table.setItem(3, 1, QTableWidgetItem(f"{tool_radius} mm"))
            self.analysis_table.setItem(3, 2, QTableWidgetItem(f"{tool_radius} mm"))

            self.analysis_table.setItem(4, 0, QTableWidgetItem("原始路径点数"))
            self.analysis_table.setItem(4, 1, QTableWidgetItem(str(len(self.original_path))))
            self.analysis_table.setItem(4, 2, QTableWidgetItem(str(len(self.original_path))))
        else:
            # 单一模式：列1=原始路径，列2=补偿路径
            comp_path = self.compensated_path
            comp_name = "B刀补" if self.compensated_path_b else "C刀补"
            self.analysis_table.setHorizontalHeaderLabels(["指标", "原始路径", comp_name])

            self.analysis_table.setItem(0, 0, QTableWidgetItem("路径点数"))
            self.analysis_table.setItem(0, 1, QTableWidgetItem(str(len(self.original_path))))
            if comp_path:
                self.analysis_table.setItem(0, 2, QTableWidgetItem(str(len(comp_path))))

            self.analysis_table.setItem(1, 0, QTableWidgetItem("路径长度"))
            self.analysis_table.setItem(1, 1, QTableWidgetItem(f"{orig_length:.2f} mm"))
            if comp_path:
                comp_length = calc_path_length(comp_path)
                self.analysis_table.setItem(1, 2, QTableWidgetItem(f"{comp_length:.2f} mm"))

            self.analysis_table.setItem(2, 0, QTableWidgetItem("刀具半径"))
            self.analysis_table.setItem(2, 1, QTableWidgetItem(f"{tool_radius} mm"))
            self.analysis_table.setItem(2, 2, QTableWidgetItem(f"{tool_radius} mm"))

            self.analysis_table.setItem(3, 0, QTableWidgetItem("刀补方向"))
            self.analysis_table.setItem(3, 1, QTableWidgetItem(direction))
            self.analysis_table.setItem(3, 2, QTableWidgetItem(direction))

            self.analysis_table.setItem(4, 0, QTableWidgetItem(""))
            self.analysis_table.setItem(4, 1, QTableWidgetItem(""))
            self.analysis_table.setItem(4, 2, QTableWidgetItem(""))

        # 更新信息标签
        info_text = f"刀补方向: {direction}\n"
        info_text += f"刀具半径: {tool_radius} mm\n"
        info_text += f"原始路径: {len(self.original_path)} 个点\n"
        if self.compensated_path_b:
            info_text += f"B刀补: {len(self.compensated_path_b)} 个点\n"
        if self.compensated_path_c:
            info_text += f"C刀补: {len(self.compensated_path_c)} 个点\n"
        info_text += f"\nB刀补特点: 拐角处圆弧过渡，尖角变圆角\n"
        info_text += f"C刀补特点: 拐角处直线交点过渡，保持尖角"
        self.info_label.setText(info_text)

    def draw_base_paths(self):
        """绘制基础路径"""
        if not self.original_path:
            return

        # 绘制原始轨迹
        orig_x = [p[0] for p in self.original_path]
        orig_y = [p[1] for p in self.original_path]
        self.canvas.axes.plot(orig_x, orig_y, 'c--', linewidth=1, label='原始轨迹', alpha=0.5)

        # 绘制补偿轨迹
        if self.show_comparison and self.compensated_path_b and self.compensated_path_c:
            comp_b_x = [p[0] for p in self.compensated_path_b]
            comp_b_y = [p[1] for p in self.compensated_path_b]
            self.canvas.axes.plot(comp_b_x, comp_b_y, 'r--', linewidth=1, label='B刀补轨迹', alpha=0.7)

            comp_c_x = [p[0] for p in self.compensated_path_c]
            comp_c_y = [p[1] for p in self.compensated_path_c]
            self.canvas.axes.plot(comp_c_x, comp_c_y, 'g--', linewidth=1, label='C刀补轨迹', alpha=0.7)
        elif self.compensated_path:
            comp_x = [p[0] for p in self.compensated_path]
            comp_y = [p[1] for p in self.compensated_path]
            self.canvas.axes.plot(comp_x, comp_y, 'g--', linewidth=1, label='补偿轨迹', alpha=0.5)

        # 设置图形属性
        self.canvas.axes.set_xlabel('X', color='white', fontproperties=self.canvas.font_prop)
        self.canvas.axes.set_ylabel('Y', color='white', fontproperties=self.canvas.font_prop)
        self.canvas.axes.set_title('刀具补偿轨迹仿真', color='white', fontsize=14, fontproperties=self.canvas.font_prop)
        if self.show_grid_cb.isChecked():
            self.canvas.axes.grid(True, color='#444444', linestyle='--', alpha=0.5)
        self.canvas.axes.set_aspect('equal')
        self.canvas.axes.legend(facecolor='#1e1e1e', edgecolor='#444444', labelcolor='white', prop=self.canvas.font_prop)

        # 设置坐标轴范围
        all_x = orig_x.copy()
        all_y = orig_y.copy()
        if self.compensated_path_b:
            all_x.extend([p[0] for p in self.compensated_path_b])
            all_y.extend([p[1] for p in self.compensated_path_b])
        if self.compensated_path_c:
            all_x.extend([p[0] for p in self.compensated_path_c])
            all_y.extend([p[1] for p in self.compensated_path_c])

        margin = 20
        self.canvas.axes.set_xlim(min(all_x) - margin, max(all_x) + margin)
        self.canvas.axes.set_ylim(min(all_y) - margin, max(all_y) + margin)

        self.canvas.draw()

    def update_simulation(self):
        """更新仿真动画"""
        if not self.is_simulating or self.is_paused:
            return

        if self.current_point_index >= self.max_simulation_steps:
            self.simulation_timer.stop()
            self.is_simulating = False
            self.start_btn.setEnabled(True)
            self.progress_bar.setValue(100)
            QMessageBox.information(self, "完成", "仿真完成！")
            return

        # 绘制当前点
        if self.current_point_index > 0:
            if self.current_point_index < len(self.original_path):
                prev_orig = self.original_path[self.current_point_index - 1]
                curr_orig = self.original_path[self.current_point_index]
                self.canvas.axes.plot([prev_orig[0], curr_orig[0]], [prev_orig[1], curr_orig[1]],
                                     'c-', linewidth=2)
            else:
                curr_orig = self.original_path[-1]

            if self.show_comparison and self.compensated_path_b and self.compensated_path_c:
                self.draw_path_step(self.compensated_path_b, self.current_point_index, 'r-', 2)
                self.draw_path_step(self.compensated_path_c, self.current_point_index, 'g-', 2)

                if self.show_tool_circle_cb.isChecked():
                    if self.current_point_index < len(self.original_path):
                        self.draw_tool_position(curr_orig[0], curr_orig[1], 'cyan',
                                              '编程位置' if self.current_point_index == 1 else "")
                    if self.current_point_index < len(self.compensated_path_b):
                        point_b = self.compensated_path_b[self.current_point_index]
                        self.draw_tool_position(point_b[0], point_b[1], 'red',
                                              'B刀补位置' if self.current_point_index == 1 else "", size=6)
                    if self.current_point_index < len(self.compensated_path_c):
                        point_c = self.compensated_path_c[self.current_point_index]
                        self.draw_tool_position(point_c[0], point_c[1], 'lime',
                                              'C刀补位置' if self.current_point_index == 1 else "", size=6)

            elif self.compensated_path:
                self.draw_path_step(self.compensated_path, self.current_point_index, 'g-', 2)

                if self.show_tool_circle_cb.isChecked():
                    if self.current_point_index < len(self.original_path):
                        self.draw_tool_position(curr_orig[0], curr_orig[1], 'cyan',
                                              '编程位置' if self.current_point_index == 1 else "")
                    if self.current_point_index < len(self.compensated_path):
                        point = self.compensated_path[self.current_point_index]
                        self.draw_tool_position(point[0], point[1], 'lime',
                                              '实际位置' if self.current_point_index == 1 else "")

            # 更新图例
            if self.current_point_index == 1:
                self.canvas.axes.legend(facecolor='#1e1e1e', edgecolor='#444444', labelcolor='white', prop=self.canvas.font_prop)

            self.canvas.draw()

        # 更新进度
        self.update_progress()

        self.current_point_index += 1

    def draw_path_step(self, path, index, style, linewidth):
        """按补偿路径自身点序逐段绘制，避免插补圆弧被跨点连线。"""
        if not path or index <= 0 or index >= len(path):
            return
        prev_point = path[index - 1]
        curr_point = path[index]
        self.canvas.axes.plot(
            [prev_point[0], curr_point[0]],
            [prev_point[1], curr_point[1]],
            style,
            linewidth=linewidth
        )

    def draw_tool_position(self, x, y, color, label="", size=8):
        """绘制刀具位置"""
        self.canvas.axes.plot(x, y, 'o', color=color, markersize=size, label=label if label else "")

        if self.show_tool_circle_cb.isChecked():
            try:
                tool_radius = float(self.tool_radius_input.text())
                circle = plt.Circle((x, y), tool_radius, color=color, fill=False, linestyle='--', alpha=0.5)
                self.canvas.axes.add_patch(circle)
            except ValueError:
                pass

    def clear_all(self):
        """清空所有输入和图形"""
        if self.is_simulating:
            self.simulation_timer.stop()
            self.is_simulating = False
            self.start_btn.setEnabled(True)

        self.show_comparison = False
        self.compensated_path_b = None
        self.compensated_path_c = None

        self.progress_bar.setValue(0)
        self.progress_label.setText("0/0")

        self.gcode_input.clear()
        self.tool_radius_input.setText("5")
        self.analysis_table.setRowCount(0)
        self.info_label.setText("等待仿真开始...")
        self.init_plot()

    def pause_simulation(self):
        """暂停/继续仿真"""
        if not self.is_simulating:
            return

        self.is_paused = not self.is_paused

        if self.is_paused:
            self.simulation_timer.stop()
            self.pause_btn.setText("继续")
        else:
            self.simulation_timer.start(self.speed_slider.value())
            self.pause_btn.setText("暂停")

    def update_speed(self, value):
        """更新速度标签，并实时调整仿真速度"""
        self.speed_value_label.setText(f"{value}ms")
        # 如果仿真正在进行且未暂停，实时更新定时器速度
        if self.is_simulating and not self.is_paused:
            self.simulation_timer.start(value)

    def update_progress(self):
        """更新进度条"""
        if self.max_simulation_steps:
            progress = int((self.current_point_index / self.max_simulation_steps) * 100)
            self.progress_bar.setValue(progress)
            self.progress_label.setText(f"{self.current_point_index}/{self.max_simulation_steps}")
