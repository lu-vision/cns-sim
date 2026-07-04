import sys
from PyQt5.QtWidgets import QApplication
import matplotlib
import matplotlib.pyplot as plt

from ui.main_window import MainWindow


def setup_matplotlib_chinese():
    """配置matplotlib中文字体"""
    # 尝试使用系统中文字体
    font_list = ['SimHei', 'Microsoft YaHei', 'STSong', 'FangSong', 'KaiTi']

    for font_name in font_list:
        try:
            matplotlib.rcParams['font.sans-serif'] = [font_name] + matplotlib.rcParams['font.sans-serif']
            matplotlib.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
            # 测试字体是否可用
            fig, ax = plt.subplots()
            ax.set_title('测试')
            plt.close(fig)
            print(f"使用字体: {font_name}")
            return
        except:
            continue

    print("警告: 未找到中文字体，中文可能显示为方块")


def main():
    # 配置matplotlib中文字体
    setup_matplotlib_chinese()

    app = QApplication(sys.argv)

    # 设置应用程序字体
    font = app.font()
    font.setFamily("Microsoft YaHei")
    font.setPointSize(10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()