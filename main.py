import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QCheckBox, QSpinBox, QComboBox,
    QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QSplitter,
    QTextEdit, QMessageBox, QFileDialog, QTabWidget, QFrame, QStatusBar,
    QRadioButton, QButtonGroup, QDesktopWidget, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QRect, QSize
from PyQt5.QtGui import QFont, QColor, QPalette

from config_manager import ConfigManager
from file_operations import FileOperationManager, ConflictMode


STYLE_SHEET = """
QMainWindow {
    background-color: #F1F5F9;
}

QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", "PingFang SC", sans-serif;
    font-size: 13px;
}

/* 头部区域 */
#HeaderFrame {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}

#TitleLabel {
    font-size: 18px;
    font-weight: bold;
    color: #1E293B;
}

#SubtitleLabel {
    font-size: 12px;
    color: #64748B;
}

#PathLabel {
    font-size: 12px;
    color: #2563EB;
}

#StatusBadge {
    background-color: #DBEAFE;
    color: #1D4ED8;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 500;
}

/* 卡片样式 */
#CardFrame {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}

#CardTitle {
    font-size: 14px;
    font-weight: 600;
    color: #1E293B;
}

/* 路径输入区域 */
#PathLineEdit {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
}

#PathLineEdit:focus {
    border: 2px solid #2563EB;
    background-color: #FFFFFF;
}

/* 按钮样式 */
QPushButton {
    padding: 8px 16px;
    border-radius: 6px;
    font-weight: 500;
    border: none;
}

/* 主按钮 - 蓝色 */
#PrimaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
}

#PrimaryButton:hover {
    background-color: #1D4ED8;
}

#PrimaryButton:pressed {
    background-color: #1E40AF;
}

#PrimaryButton:disabled {
    background-color: #94A3B8;
    color: #E2E8F0;
}

/* 次按钮 - 绿色 */
#SuccessButton {
    background-color: #10B981;
    color: #FFFFFF;
}

#SuccessButton:hover {
    background-color: #059669;
}

#SuccessButton:pressed {
    background-color: #047857;
}

#SuccessButton:disabled {
    background-color: #94A3B8;
    color: #E2E8F0;
}

/* 默认按钮 */
#DefaultButton {
    background-color: #F1F5F9;
    color: #475569;
    border: 1px solid #E2E8F0;
}

#DefaultButton:hover {
    background-color: #E2E8F0;
    color: #1E293B;
}

#DefaultButton:pressed {
    background-color: #CBD5E1;
}

#DefaultButton:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border: 1px solid #E2E8F0;
}

/* 警告按钮 */
#WarningButton {
    background-color: #F59E0B;
    color: #FFFFFF;
}

#WarningButton:hover {
    background-color: #D97706;
}

#WarningButton:pressed {
    background-color: #B45309;
}

#WarningButton:disabled {
    background-color: #94A3B8;
    color: #E2E8F0;
}

/* 危险按钮 */
#DangerButton {
    background-color: #EF4444;
    color: #FFFFFF;
}

#DangerButton:hover {
    background-color: #DC2626;
}

#DangerButton:pressed {
    background-color: #B91C1C;
}

#DangerButton:disabled {
    background-color: #94A3B8;
    color: #E2E8F0;
}

/* 输入框 */
QLineEdit {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px 10px;
}

QLineEdit:focus {
    border: 2px solid #2563EB;
    background-color: #FFFFFF;
}

QLineEdit:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
}

/* 复选框 */
QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #CBD5E1;
}

QCheckBox::indicator:checked {
    background-color: #2563EB;
    border-color: #2563EB;
}

QCheckBox::indicator:hover {
    border-color: #2563EB;
}

/* 单选按钮 */
QRadioButton {
    spacing: 8px;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #CBD5E1;
}

QRadioButton::indicator:checked {
    background-color: #2563EB;
    border-color: #2563EB;
}

QRadioButton::indicator:hover {
    border-color: #2563EB;
}

/* 下拉框 */
QComboBox {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px 10px;
    min-width: 100px;
}

QComboBox:focus {
    border: 2px solid #2563EB;
    background-color: #FFFFFF;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    selection-background-color: #DBEAFE;
    selection-color: #1E293B;
}

/* 数字输入框 */
QSpinBox {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px 10px;
}

QSpinBox:focus {
    border: 2px solid #2563EB;
    background-color: #FFFFFF;
}

/* 表格 */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    gridline-color: #F1F5F9;
    selection-background-color: #DBEAFE;
    selection-color: #1E293B;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #F1F5F9;
}

QTableWidget::item:selected {
    background-color: #DBEAFE;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #475569;
    padding: 10px 8px;
    border: none;
    border-bottom: 2px solid #E2E8F0;
    font-weight: 600;
}

QTableCornerButton::section {
    background-color: #F8FAFC;
    border: none;
    border-bottom: 2px solid #E2E8F0;
}

/* 滚动条 */
QScrollBar:vertical {
    background-color: #F1F5F9;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #CBD5E1;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #94A3B8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #F1F5F9;
    height: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #CBD5E1;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #94A3B8;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* 文本编辑框 */
QTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 10px;
    font-family: "Consolas", "Microsoft YaHei Mono", monospace;
    font-size: 12px;
}

/* 标签页 */
QTabWidget::pane {
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    background-color: #FFFFFF;
    top: -1px;
}

QTabBar::tab {
    background-color: #F1F5F9;
    color: #64748B;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #1E293B;
    font-weight: 600;
}

QTabBar::tab:hover:!selected {
    background-color: #E2E8F0;
    color: #475569;
}

/* 分组框 */
QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 16px;
    font-weight: 600;
    color: #1E293B;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    top: 8px;
}

/* 消息框 */
QMessageBox {
    background-color: #FFFFFF;
}

QMessageBox QLabel {
    color: #1E293B;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* 状态栏 */
QStatusBar {
    background-color: #FFFFFF;
    border-top: 1px solid #E2E8F0;
    color: #64748B;
}

/* 分隔线 */
#SeparatorLine {
    background-color: #E2E8F0;
    max-height: 1px;
    min-height: 1px;
}

/* 统计标签 */
#StatLabel {
    font-size: 13px;
    font-weight: 500;
    padding: 4px 8px;
    border-radius: 4px;
}

#StatSuccess {
    background-color: #D1FAE5;
    color: #065F46;
}

#StatSkipped {
    background-color: #FEF3C7;
    color: #92400E;
}

#StatFailed {
    background-color: #FEE2E2;
    color: #991B1B;
}
"""


class FileRenamerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.file_manager = FileOperationManager()
        self.file_manager.set_log_callback(self.append_log)
        
        self.success_count = 0
        self.skipped_count = 0
        self.failed_count = 0
        
        self._init_ui()
        self._load_config()
        self._connect_signals()
        self._show_and_activate()

    def _init_ui(self):
        self.setWindowTitle("文件批量重命名与整理助手")
        self.setMinimumSize(1400, 900)
        self.setStyleSheet(STYLE_SHEET)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header_frame = QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.setSpacing(16)

        left_header = QVBoxLayout()
        left_header.setSpacing(4)
        
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        icon_label = QLabel("🔧")
        icon_label.setStyleSheet("font-size: 24px;")
        self.title_label = QLabel("文件批量重命名与整理助手")
        self.title_label.setObjectName("TitleLabel")
        title_layout.addWidget(icon_label)
        title_layout.addWidget(self.title_label)
        title_layout.addStretch()
        left_header.addLayout(title_layout)

        subtitle_label = QLabel("高效、安全的文件管理工具 - 支持批量重命名与自动整理")
        subtitle_label.setObjectName("SubtitleLabel")
        left_header.addWidget(subtitle_label)
        
        header_layout.addLayout(left_header, 1)

        right_header = QVBoxLayout()
        right_header.setSpacing(8)
        right_header.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        path_layout = QHBoxLayout()
        path_layout.setSpacing(8)
        path_icon = QLabel("📁")
        path_icon.setStyleSheet("font-size: 14px;")
        self.path_display_label = QLabel("当前目录: 未选择")
        self.path_display_label.setObjectName("PathLabel")
        path_layout.addWidget(path_icon)
        path_layout.addWidget(self.path_display_label)
        path_layout.addStretch()
        right_header.addLayout(path_layout)

        status_layout = QHBoxLayout()
        status_layout.setSpacing(8)
        status_layout.setAlignment(Qt.AlignRight)
        self.status_badge = QLabel("就绪")
        self.status_badge.setObjectName("StatusBadge")
        self.file_count_label = QLabel("")
        self.file_count_label.setStyleSheet("color: #64748B; font-size: 12px;")
        status_layout.addWidget(self.file_count_label)
        status_layout.addWidget(self.status_badge)
        right_header.addLayout(status_layout)

        header_layout.addLayout(right_header)
        main_layout.addWidget(header_frame)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(24, 20, 24, 20)
        content_layout.setSpacing(16)

        path_card = QFrame()
        path_card.setObjectName("CardFrame")
        path_card_layout = QVBoxLayout(path_card)
        path_card_layout.setContentsMargins(20, 16, 20, 16)
        path_card_layout.setSpacing(12)

        path_title_layout = QHBoxLayout()
        path_title_icon = QLabel("📂")
        path_title_icon.setStyleSheet("font-size: 16px;")
        path_title_label = QLabel("文件夹选择")
        path_title_label.setObjectName("CardTitle")
        path_title_layout.addWidget(path_title_icon)
        path_title_layout.addWidget(path_title_label)
        path_title_layout.addStretch()
        path_card_layout.addLayout(path_title_layout)

        path_input_layout = QHBoxLayout()
        path_input_layout.setSpacing(12)

        self.folder_path_edit = QLineEdit()
        self.folder_path_edit.setObjectName("PathLineEdit")
        self.folder_path_edit.setPlaceholderText("请选择或输入文件夹路径...")
        self.folder_path_edit.setMinimumHeight(40)
        path_input_layout.addWidget(self.folder_path_edit, 1)

        self.select_folder_btn = QPushButton(" 选择文件夹")
        self.select_folder_btn.setObjectName("DefaultButton")
        self.select_folder_btn.setMinimumHeight(40)
        self.select_folder_btn.setCursor(Qt.PointingHandCursor)
        path_input_layout.addWidget(self.select_folder_btn)

        self.scan_btn = QPushButton(" 扫描文件")
        self.scan_btn.setObjectName("PrimaryButton")
        self.scan_btn.setMinimumHeight(40)
        self.scan_btn.setEnabled(False)
        self.scan_btn.setCursor(Qt.PointingHandCursor)
        path_input_layout.addWidget(self.scan_btn)

        self.recursive_check = QCheckBox("包含子文件夹")
        self.recursive_check.setStyleSheet("padding: 0 8px;")
        path_input_layout.addWidget(self.recursive_check)

        path_card_layout.addLayout(path_input_layout)
        content_layout.addWidget(path_card)

        main_splitter = QSplitter(Qt.Horizontal)
        main_splitter.setHandleWidth(4)
        main_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #E2E8F0;
                border-radius: 2px;
            }
            QSplitter::handle:hover {
                background-color: #94A3B8;
            }
        """)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        tab_widget = QTabWidget()
        tab_widget.setDocumentMode(True)
        tab_widget.setMovable(False)

        rename_tab = QWidget()
        rename_layout = QVBoxLayout(rename_tab)
        rename_layout.setContentsMargins(16, 16, 16, 16)
        rename_layout.setSpacing(12)

        rules_card = QFrame()
        rules_card.setObjectName("CardFrame")
        rules_card_layout = QVBoxLayout(rules_card)
        rules_card_layout.setContentsMargins(16, 16, 16, 16)
        rules_card_layout.setSpacing(12)

        prefix_row = QHBoxLayout()
        prefix_row.setSpacing(10)
        prefix_icon = QLabel("➕")
        prefix_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        prefix_row.addWidget(prefix_icon)
        prefix_label = QLabel("前缀:")
        prefix_label.setMinimumWidth(40)
        prefix_row.addWidget(prefix_label)
        self.prefix_edit = QLineEdit()
        self.prefix_edit.setPlaceholderText("例如: 图片_")
        self.prefix_edit.setMinimumHeight(30)
        prefix_row.addWidget(self.prefix_edit, 1)
        rules_card_layout.addLayout(prefix_row)

        suffix_row = QHBoxLayout()
        suffix_row.setSpacing(10)
        suffix_icon = QLabel("➕")
        suffix_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        suffix_row.addWidget(suffix_icon)
        suffix_label = QLabel("后缀:")
        suffix_label.setMinimumWidth(40)
        suffix_row.addWidget(suffix_label)
        self.suffix_edit = QLineEdit()
        self.suffix_edit.setPlaceholderText("例如: _备份")
        self.suffix_edit.setMinimumHeight(30)
        suffix_row.addWidget(self.suffix_edit, 1)
        rules_card_layout.addLayout(suffix_row)

        separator1 = QFrame()
        separator1.setFrameShape(QFrame.HLine)
        separator1.setStyleSheet("background-color: #E2E8F0;")
        separator1.setMaximumHeight(1)
        rules_card_layout.addWidget(separator1)

        number_row = QHBoxLayout()
        number_row.setSpacing(10)
        number_icon = QLabel("🔢")
        number_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        number_row.addWidget(number_icon)
        self.enable_number_check = QCheckBox("启用序号")
        number_row.addWidget(self.enable_number_check)
        number_row.addSpacing(20)
        number_row.addWidget(QLabel("起始:"))
        self.start_number_spin = QSpinBox()
        self.start_number_spin.setRange(0, 999999)
        self.start_number_spin.setValue(1)
        self.start_number_spin.setEnabled(False)
        self.start_number_spin.setMinimumHeight(30)
        number_row.addWidget(self.start_number_spin)
        number_row.addWidget(QLabel("位数:"))
        self.number_padding_spin = QSpinBox()
        self.number_padding_spin.setRange(0, 10)
        self.number_padding_spin.setValue(2)
        self.number_padding_spin.setSpecialValueText("不启用")
        self.number_padding_spin.setEnabled(False)
        self.number_padding_spin.setMinimumHeight(30)
        number_row.addWidget(self.number_padding_spin)
        number_row.addStretch()
        rules_card_layout.addLayout(number_row)

        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setStyleSheet("background-color: #E2E8F0;")
        separator2.setMaximumHeight(1)
        rules_card_layout.addWidget(separator2)

        replace_row = QHBoxLayout()
        replace_row.setSpacing(10)
        replace_icon = QLabel("🔄")
        replace_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        replace_row.addWidget(replace_icon)
        replace_label = QLabel("替换:")
        replace_label.setMinimumWidth(40)
        replace_row.addWidget(replace_label)
        replace_row.addWidget(QLabel("查找:"))
        self.replace_old_edit = QLineEdit()
        self.replace_old_edit.setPlaceholderText("旧字符")
        self.replace_old_edit.setMinimumHeight(30)
        replace_row.addWidget(self.replace_old_edit, 1)
        replace_row.addWidget(QLabel("→"))
        replace_row.addWidget(QLabel("新字符:"))
        self.replace_new_edit = QLineEdit()
        self.replace_new_edit.setPlaceholderText("新字符")
        self.replace_new_edit.setMinimumHeight(30)
        replace_row.addWidget(self.replace_new_edit, 1)
        rules_card_layout.addLayout(replace_row)

        separator3 = QFrame()
        separator3.setFrameShape(QFrame.HLine)
        separator3.setStyleSheet("background-color: #E2E8F0;")
        separator3.setMaximumHeight(1)
        rules_card_layout.addWidget(separator3)

        options_row = QHBoxLayout()
        options_row.setSpacing(10)
        options_icon = QLabel("⚙️")
        options_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        options_row.addWidget(options_icon)
        self.include_extension_check = QCheckBox("替换/修改包含文件扩展名")
        options_row.addWidget(self.include_extension_check)
        options_row.addStretch()
        rules_card_layout.addLayout(options_row)

        rename_layout.addWidget(rules_card)

        rename_action_layout = QHBoxLayout()
        rename_action_layout.setSpacing(12)
        self.preview_rename_btn = QPushButton(" 生成重命名预览")
        self.preview_rename_btn.setObjectName("PrimaryButton")
        self.preview_rename_btn.setMinimumHeight(40)
        self.preview_rename_btn.setEnabled(False)
        self.preview_rename_btn.setCursor(Qt.PointingHandCursor)
        self.execute_rename_btn = QPushButton(" 执行重命名")
        self.execute_rename_btn.setObjectName("SuccessButton")
        self.execute_rename_btn.setMinimumHeight(40)
        self.execute_rename_btn.setEnabled(False)
        self.execute_rename_btn.setCursor(Qt.PointingHandCursor)
        rename_action_layout.addWidget(self.preview_rename_btn)
        rename_action_layout.addWidget(self.execute_rename_btn)
        rename_action_layout.addStretch()
        rename_layout.addLayout(rename_action_layout)
        rename_layout.addStretch()

        tab_widget.addTab(rename_tab, " 📝 批量重命名")

        organize_tab = QWidget()
        organize_layout = QVBoxLayout(organize_tab)
        organize_layout.setContentsMargins(16, 16, 16, 16)
        organize_layout.setSpacing(12)

        organize_card = QFrame()
        organize_card.setObjectName("CardFrame")
        organize_card_layout = QVBoxLayout(organize_card)
        organize_card_layout.setContentsMargins(16, 16, 16, 16)
        organize_card_layout.setSpacing(12)

        mode_row = QHBoxLayout()
        mode_row.setSpacing(10)
        mode_icon = QLabel("📊")
        mode_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        mode_row.addWidget(mode_icon)
        mode_label = QLabel("模式:")
        mode_label.setMinimumWidth(40)
        mode_row.addWidget(mode_label)
        self.organize_by_type_radio = QRadioButton("按文件类型分类")
        self.organize_by_date_radio = QRadioButton("按修改日期分类")
        self.organize_mode_group = QButtonGroup()
        self.organize_mode_group.addButton(self.organize_by_type_radio)
        self.organize_mode_group.addButton(self.organize_by_date_radio)
        self.organize_by_type_radio.setChecked(True)
        mode_row.addWidget(self.organize_by_type_radio)
        mode_row.addWidget(self.organize_by_date_radio)
        mode_row.addSpacing(20)
        date_format_layout = QHBoxLayout()
        date_format_layout.setSpacing(8)
        date_format_layout.addWidget(QLabel("日期格式:"))
        self.date_format_combo = QComboBox()
        self.date_format_combo.addItems(["%Y-%m", "%Y-%m-%d", "%Y", "%Y年%m月"])
        self.date_format_combo.setEnabled(False)
        self.date_format_combo.setMinimumHeight(30)
        date_format_layout.addWidget(self.date_format_combo)
        mode_row.addLayout(date_format_layout)
        mode_row.addStretch()
        organize_card_layout.addLayout(mode_row)

        separator4 = QFrame()
        separator4.setFrameShape(QFrame.HLine)
        separator4.setStyleSheet("background-color: #E2E8F0;")
        separator4.setMaximumHeight(1)
        organize_card_layout.addWidget(separator4)

        type_groups_row = QHBoxLayout()
        type_groups_row.setSpacing(10)
        type_groups_icon = QLabel("📁")
        type_groups_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        type_groups_row.addWidget(type_groups_icon)
        type_groups_label = QLabel("类型分组:")
        type_groups_label.setMinimumWidth(60)
        type_groups_row.addWidget(type_groups_label)
        type_groups_desc = QLabel("格式: 文件夹名: .扩展名1, .扩展名2 (每行一个分组)")
        type_groups_desc.setStyleSheet("color: #64748B; font-size: 12px;")
        type_groups_row.addWidget(type_groups_desc)
        type_groups_row.addStretch()
        organize_card_layout.addLayout(type_groups_row)

        self.type_groups_text = QTextEdit()
        self.type_groups_text.setPlaceholderText(
            "图片: .jpg, .jpeg, .png, .gif\n文档: .doc, .docx, .pdf, .txt\n视频: .mp4, .avi, .mkv\n音频: .mp3, .wav, .flac\n压缩包: .zip, .rar, .7z"
        )
        self.type_groups_text.setMaximumHeight(140)
        self.type_groups_text.setMinimumHeight(100)
        organize_card_layout.addWidget(self.type_groups_text)

        organize_layout.addWidget(organize_card)

        organize_action_layout = QHBoxLayout()
        organize_action_layout.setSpacing(12)
        self.preview_organize_btn = QPushButton(" 生成整理预览")
        self.preview_organize_btn.setObjectName("PrimaryButton")
        self.preview_organize_btn.setMinimumHeight(40)
        self.preview_organize_btn.setEnabled(False)
        self.preview_organize_btn.setCursor(Qt.PointingHandCursor)
        self.execute_organize_btn = QPushButton(" 执行整理")
        self.execute_organize_btn.setObjectName("SuccessButton")
        self.execute_organize_btn.setMinimumHeight(40)
        self.execute_organize_btn.setEnabled(False)
        self.execute_organize_btn.setCursor(Qt.PointingHandCursor)
        organize_action_layout.addWidget(self.preview_organize_btn)
        organize_action_layout.addWidget(self.execute_organize_btn)
        organize_action_layout.addStretch()
        organize_layout.addLayout(organize_action_layout)
        organize_layout.addStretch()

        tab_widget.addTab(organize_tab, " 📁 自动整理")

        left_layout.addWidget(tab_widget)

        conflict_card = QFrame()
        conflict_card.setObjectName("CardFrame")
        conflict_layout = QHBoxLayout(conflict_card)
        conflict_layout.setContentsMargins(16, 12, 16, 12)
        conflict_layout.setSpacing(10)
        conflict_icon = QLabel("⚠️")
        conflict_icon.setStyleSheet("font-size: 16px; padding: 2px;")
        conflict_layout.addWidget(conflict_icon)
        conflict_label = QLabel("重名处理:")
        conflict_label.setMinimumWidth(60)
        conflict_layout.addWidget(conflict_label)

        self.conflict_skip_radio = QRadioButton("跳过")
        self.conflict_overwrite_radio = QRadioButton("覆盖")
        self.conflict_auto_radio = QRadioButton("自动重命名")
        self.conflict_auto_radio.setChecked(True)

        self.conflict_group = QButtonGroup()
        self.conflict_group.addButton(self.conflict_skip_radio)
        self.conflict_group.addButton(self.conflict_overwrite_radio)
        self.conflict_group.addButton(self.conflict_auto_radio)

        conflict_layout.addWidget(self.conflict_skip_radio)
        conflict_layout.addWidget(self.conflict_overwrite_radio)
        conflict_layout.addWidget(self.conflict_auto_radio)
        conflict_layout.addStretch()
        left_layout.addWidget(conflict_card)

        main_splitter.addWidget(left_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)

        preview_card = QFrame()
        preview_card.setObjectName("CardFrame")
        preview_layout = QVBoxLayout(preview_card)
        preview_layout.setContentsMargins(16, 16, 16, 16)
        preview_layout.setSpacing(12)

        preview_title_layout = QHBoxLayout()
        preview_title_icon = QLabel("📋")
        preview_title_icon.setStyleSheet("font-size: 16px;")
        preview_title_label = QLabel("文件预览列表")
        preview_title_label.setObjectName("CardTitle")
        preview_title_layout.addWidget(preview_title_icon)
        preview_title_layout.addWidget(preview_title_label)
        preview_title_layout.addStretch()
        preview_layout.addLayout(preview_title_layout)

        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(4)
        self.preview_table.setHorizontalHeaderLabels(["序号", "原文件名", "新文件名/目标文件夹", "状态"])
        self.preview_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.preview_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.preview_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.preview_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.preview_table.setColumnWidth(0, 60)
        self.preview_table.setColumnWidth(3, 100)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.preview_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.preview_table.setMinimumHeight(300)
        preview_layout.addWidget(self.preview_table, 1)

        right_layout.addWidget(preview_card, 2)

        log_card = QFrame()
        log_card.setObjectName("CardFrame")
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(16, 16, 16, 16)
        log_layout.setSpacing(12)

        log_title_layout = QHBoxLayout()
        log_title_icon = QLabel("📝")
        log_title_icon.setStyleSheet("font-size: 16px;")
        log_title_label = QLabel("操作日志")
        log_title_label.setObjectName("CardTitle")
        log_title_layout.addWidget(log_title_icon)
        log_title_layout.addWidget(log_title_label)

        self.success_stat = QLabel("成功: 0")
        self.success_stat.setObjectName("StatLabel")
        self.success_stat.setStyleSheet("background-color: #D1FAE5; color: #065F46; padding: 4px 12px; border-radius: 4px;")
        self.skipped_stat = QLabel("跳过: 0")
        self.skipped_stat.setObjectName("StatLabel")
        self.skipped_stat.setStyleSheet("background-color: #FEF3C7; color: #92400E; padding: 4px 12px; border-radius: 4px;")
        self.failed_stat = QLabel("失败: 0")
        self.failed_stat.setObjectName("StatLabel")
        self.failed_stat.setStyleSheet("background-color: #FEE2E2; color: #991B1B; padding: 4px 12px; border-radius: 4px;")

        log_title_layout.addWidget(self.success_stat)
        log_title_layout.addWidget(self.skipped_stat)
        log_title_layout.addWidget(self.failed_stat)
        log_title_layout.addStretch()

        self.undo_btn = QPushButton(" 撤销")
        self.undo_btn.setObjectName("WarningButton")
        self.undo_btn.setMinimumHeight(32)
        self.undo_btn.setEnabled(False)
        self.undo_btn.setCursor(Qt.PointingHandCursor)
        self.clear_log_btn = QPushButton(" 清空")
        self.clear_log_btn.setObjectName("DefaultButton")
        self.clear_log_btn.setMinimumHeight(32)
        self.clear_log_btn.setCursor(Qt.PointingHandCursor)
        log_title_layout.addWidget(self.undo_btn)
        log_title_layout.addWidget(self.clear_log_btn)

        log_layout.addLayout(log_title_layout)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(180)
        log_layout.addWidget(self.log_text)

        right_layout.addWidget(log_card, 1)

        main_splitter.addWidget(right_panel)
        main_splitter.setSizes([450, 550])

        content_layout.addWidget(main_splitter, 1)
        main_layout.addWidget(content_widget)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪 - 请选择文件夹开始")

    def _load_config(self):
        config = self.config_manager

        last_folder = config.get("last_folder", "")
        self.folder_path_edit.setText(last_folder)
        self.scan_btn.setEnabled(bool(last_folder and os.path.isdir(last_folder)))

        rename_rules = config.get("rename_rules", {})
        self.prefix_edit.setText(rename_rules.get("prefix", ""))
        self.suffix_edit.setText(rename_rules.get("suffix", ""))
        self.start_number_spin.setValue(rename_rules.get("start_number", 1))
        padding = rename_rules.get("number_padding", 2)
        if padding > 0:
            self.number_padding_spin.setValue(padding)
            self.enable_number_check.setChecked(True)
            self.start_number_spin.setEnabled(True)
            self.number_padding_spin.setEnabled(True)
        else:
            self.number_padding_spin.setValue(0)
            self.enable_number_check.setChecked(False)
        self.replace_old_edit.setText(rename_rules.get("replace_old", ""))
        self.replace_new_edit.setText(rename_rules.get("replace_new", ""))
        self.include_extension_check.setChecked(rename_rules.get("include_extension", False))

        organize_rules = config.get("organize_rules", {})
        mode = organize_rules.get("mode", "type")
        if mode == "type":
            self.organize_by_type_radio.setChecked(True)
        else:
            self.organize_by_date_radio.setChecked(True)
            self.date_format_combo.setEnabled(True)

        date_format = organize_rules.get("date_format", "%Y-%m")
        index = self.date_format_combo.findText(date_format)
        if index >= 0:
            self.date_format_combo.setCurrentIndex(index)

        type_groups = organize_rules.get("type_groups", {})
        if not type_groups:
            type_groups = {
                "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"],
                "文档": [".doc", ".docx", ".pdf", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
                "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
                "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg"],
                "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"]
            }
        type_groups_text = "\n".join([f"{k}: {', '.join(v)}" for k, v in type_groups.items()])
        self.type_groups_text.setPlainText(type_groups_text)

        conflict = config.get("conflict_handling", "auto_rename")
        if conflict == "skip":
            self.conflict_skip_radio.setChecked(True)
        elif conflict == "overwrite":
            self.conflict_overwrite_radio.setChecked(True)
        else:
            self.conflict_auto_radio.setChecked(True)

        geo = config.get("window_geometry", {})
        if geo:
            self._restore_window_geometry(geo)
        else:
            self._center_window()

        last_folder = config.get("last_folder", "")
        if last_folder and os.path.isdir(last_folder):
            self.path_display_label.setText(f"当前目录: {last_folder}")
            self.status_bar.showMessage(f"已恢复上次文件夹: {last_folder}")
            self.append_log(f"程序启动，已恢复上次文件夹: {last_folder}")

    def _restore_window_geometry(self, geo):
        try:
            x = geo.get("x", 100)
            y = geo.get("y", 100)
            width = geo.get("width", 1200)
            height = geo.get("height", 800)

            desktop = QApplication.desktop()
            if desktop is None:
                self._center_window()
                return

            screen_count = desktop.screenCount()
            window_rect = QRect(x, y, width, height)
            is_visible = False

            for i in range(screen_count):
                screen_geometry = desktop.availableGeometry(i)
                if screen_geometry.intersects(window_rect):
                    is_visible = True
                    break

            min_visible = 50
            for i in range(screen_count):
                screen_geometry = desktop.availableGeometry(i)
                intersection = screen_geometry.intersected(window_rect)
                if intersection.width() >= min_visible and intersection.height() >= min_visible:
                    is_visible = True
                    break

            if is_visible and width > 0 and height > 0:
                self.resize(width, height)
                self.move(x, y)
                self.append_log(f"窗口位置已恢复: ({x}, {y}), 大小: {width}x{height}")
            else:
                self._center_window()
                if not is_visible:
                    self.append_log(f"警告: 保存的窗口位置 ({x}, {y}) 不在可视区域内，已重置到屏幕中央")
                else:
                    self.append_log(f"警告: 保存的窗口尺寸异常，已重置到屏幕中央")

        except Exception as e:
            import traceback
            self.append_log(f"恢复窗口位置时出错: {str(e)}\n{traceback.format_exc()}")
            self._center_window()

    def _center_window(self):
        try:
            desktop = QApplication.desktop()
            if desktop is None:
                self.resize(1400, 900)
                return

            screen_geometry = desktop.availableGeometry(desktop.primaryScreen())

            default_width = 1400
            default_height = 900
            width = min(default_width, screen_geometry.width() - 100)
            height = min(default_height, screen_geometry.height() - 100)

            x = screen_geometry.x() + (screen_geometry.width() - width) // 2
            y = screen_geometry.y() + (screen_geometry.height() - height) // 2

            self.resize(width, height)
            self.move(x, y)
            self.append_log(f"窗口已居中: 位置 ({x}, {y}), 大小: {width}x{height}")

        except Exception as e:
            import traceback
            self.append_log(f"居中窗口时出错: {str(e)}\n{traceback.format_exc()}")
            self.resize(1400, 900)

    def _show_and_activate(self):
        try:
            self.show()
            self.showNormal()
            self.raise_()
            self.activateWindow()
            self.append_log("窗口已显示并激活")
        except Exception as e:
            import traceback
            self.append_log(f"显示窗口时出错: {str(e)}\n{traceback.format_exc()}")

    def _connect_signals(self):
        self.select_folder_btn.clicked.connect(self._select_folder)
        self.folder_path_edit.textChanged.connect(self._on_folder_path_changed)
        self.scan_btn.clicked.connect(self._scan_files)

        self.enable_number_check.stateChanged.connect(self._on_number_check_changed)
        self.organize_mode_group.buttonClicked.connect(self._on_organize_mode_changed)

        self.preview_rename_btn.clicked.connect(self._preview_rename)
        self.execute_rename_btn.clicked.connect(self._execute_rename)
        self.preview_organize_btn.clicked.connect(self._preview_organize)
        self.execute_organize_btn.clicked.connect(self._execute_organize)

        self.undo_btn.clicked.connect(self._undo_operation)
        self.clear_log_btn.clicked.connect(self._clear_log)

        self.conflict_group.buttonClicked.connect(self._save_config)
        self.include_extension_check.stateChanged.connect(self._save_config)

    def _select_folder(self):
        current_path = self.folder_path_edit.text()
        if not current_path or not os.path.isdir(current_path):
            current_path = os.path.expanduser("~")

        folder = QFileDialog.getExistingDirectory(self, "选择文件夹", current_path)
        if folder:
            self.folder_path_edit.setText(folder)

    def _on_folder_path_changed(self, path):
        exists = os.path.isdir(path)
        self.scan_btn.setEnabled(exists)
        if exists:
            self.path_display_label.setText(f"当前目录: {path}")
            self.status_bar.showMessage(f"文件夹已选择: {path}")
            self.status_badge.setText("已选择")
        else:
            self.path_display_label.setText("当前目录: 未选择")
            self.status_bar.showMessage("就绪 - 请选择有效的文件夹")
            self.status_badge.setText("就绪")

    def _scan_files(self):
        try:
            folder = self.folder_path_edit.text().strip()
            if not folder or not os.path.isdir(folder):
                QMessageBox.warning(self, "警告", "请选择有效的文件夹")
                self.append_log("警告: 请选择有效的文件夹")
                return

            recursive = self.recursive_check.isChecked()
            scan_mode = "递归扫描" if recursive else "仅当前目录"
            self.append_log(f"正在扫描文件夹: {folder} ({scan_mode})")
            self.status_bar.showMessage(f"正在扫描...")
            self.status_badge.setText("扫描中...")

            files = self.file_manager.scan_folder(folder, recursive)

            if len(files) == 0:
                if recursive:
                    msg = "当前文件夹及其子文件夹中没有找到任何文件。"
                    hint = ""
                else:
                    msg = "当前文件夹中没有找到任何文件。\n\n提示：如果文件在子文件夹中，请勾选\"包含子文件夹\"后重试。"
                    hint = " 请考虑勾选'包含子文件夹'"
                QMessageBox.information(self, "扫描结果", msg)
                self.append_log(f"扫描完成: 未找到任何文件。{hint}")
                self.status_bar.showMessage("扫描完成: 未找到文件")
                self.status_badge.setText("无文件")
                self.file_count_label.setText("")
            else:
                self.append_log(f"扫描完成: 共找到 {len(files)} 个文件")
                self.file_count_label.setText(f"共 {len(files)} 个文件")
                self.status_badge.setText("已扫描")

            self._refresh_preview_table(files)

            self.preview_rename_btn.setEnabled(len(files) > 0)
            self.preview_organize_btn.setEnabled(len(files) > 0)
            self.execute_rename_btn.setEnabled(False)
            self.execute_organize_btn.setEnabled(False)

            if len(files) > 0:
                self.status_bar.showMessage(f"已扫描 {len(files)} 个文件 - 请点击\"生成预览\"查看效果")
            else:
                self.status_bar.showMessage(f"已扫描 0 个文件")

        except Exception as e:
            import traceback
            error_msg = f"扫描文件出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            self.status_badge.setText("错误")
            QMessageBox.critical(self, "错误", f"扫描文件时发生错误:\n{str(e)}")

    def _refresh_preview_table(self, files=None, mode="list"):
        try:
            self.preview_table.setRowCount(0)

            if files is None:
                files = self.file_manager.files

            if not files:
                self.append_log("警告: 没有文件可显示")
                return

            for i, file_item in enumerate(files):
                row = self.preview_table.rowCount()
                self.preview_table.insertRow(row)

                self.preview_table.setItem(row, 0, QTableWidgetItem(str(i + 1)))
                self.preview_table.setItem(row, 1, QTableWidgetItem(file_item.original_name))

                if mode == "rename" and file_item.new_name:
                    new_name_item = QTableWidgetItem(file_item.new_name)
                    if file_item.original_name != file_item.new_name:
                        new_name_item.setForeground(QColor("#2563EB"))
                    self.preview_table.setItem(row, 2, new_name_item)
                elif mode == "organize":
                    try:
                        target_folder = self.file_manager.organize_rules.get_target_folder(file_item)
                        folder_item = QTableWidgetItem(target_folder)
                        folder_item.setForeground(QColor("#10B981"))
                        self.preview_table.setItem(row, 2, folder_item)
                    except Exception as e:
                        self.preview_table.setItem(row, 2, QTableWidgetItem(f"错误: {str(e)}"))
                else:
                    self.preview_table.setItem(row, 2, QTableWidgetItem("-"))

                status_item = QTableWidgetItem(file_item.status)
                if file_item.status == "success":
                    status_item.setForeground(QColor("#10B981"))
                elif file_item.status == "skipped":
                    status_item.setForeground(QColor("#F59E0B"))
                elif file_item.status == "failed":
                    status_item.setForeground(QColor("#EF4444"))
                self.preview_table.setItem(row, 3, status_item)

            self.preview_table.scrollToTop()
            self.append_log(f"刷新预览表格完成，共 {len(files)} 个文件，模式: {mode}")
        except Exception as e:
            import traceback
            error_msg = f"刷新预览表格出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            QMessageBox.critical(self, "错误", f"刷新预览表格时发生错误:\n{str(e)}")

    def _on_number_check_changed(self, state):
        enabled = state == Qt.Checked
        self.start_number_spin.setEnabled(enabled)
        self.number_padding_spin.setEnabled(enabled)

    def _on_organize_mode_changed(self, button):
        is_date = button == self.organize_by_date_radio
        self.date_format_combo.setEnabled(is_date)

    def _update_rules_from_ui(self):
        try:
            rules = self.file_manager.rename_rules
            rules.prefix = self.prefix_edit.text()
            rules.suffix = self.suffix_edit.text()
            rules.start_number = self.start_number_spin.value()
            rules.number_padding = self.number_padding_spin.value() if self.enable_number_check.isChecked() else 0
            rules.replace_old = self.replace_old_edit.text()
            rules.replace_new = self.replace_new_edit.text()
            rules.include_extension = self.include_extension_check.isChecked()

            organize_rules = self.file_manager.organize_rules
            organize_rules.mode = "type" if self.organize_by_type_radio.isChecked() else "date"
            organize_rules.date_format = self.date_format_combo.currentText()

            type_groups_text = self.type_groups_text.toPlainText().strip()
            default_type_groups = {
                "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"],
                "文档": [".doc", ".docx", ".pdf", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
                "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
                "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg"],
                "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"]
            }

            if type_groups_text:
                type_groups = {}
                parse_success = False
                for line in type_groups_text.split("\n"):
                    line = line.strip()
                    if ":" in line:
                        folder_name, exts_str = line.split(":", 1)
                        folder_name = folder_name.strip()
                        exts = [e.strip() for e in exts_str.split(",") if e.strip()]
                        if folder_name and exts:
                            type_groups[folder_name] = exts
                            parse_success = True

                if parse_success and type_groups:
                    organize_rules.type_groups = type_groups
                else:
                    self.append_log("警告: 类型分组格式不正确，使用默认分组")
                    organize_rules.type_groups = default_type_groups
            else:
                organize_rules.type_groups = default_type_groups

            if self.conflict_skip_radio.isChecked():
                self.file_manager.conflict_mode = ConflictMode.SKIP
            elif self.conflict_overwrite_radio.isChecked():
                self.file_manager.conflict_mode = ConflictMode.OVERWRITE
            else:
                self.file_manager.conflict_mode = ConflictMode.AUTO_RENAME
        except Exception as e:
            import traceback
            self.append_log(f"更新规则时出错: {str(e)}\n{traceback.format_exc()}")
            raise

    def _preview_rename(self):
        try:
            self.append_log("正在生成重命名预览...")
            self.status_badge.setText("处理中...")

            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件")
                self.append_log("警告: 没有文件可预览，请先扫描文件")
                self.status_badge.setText("就绪")
                return

            self._update_rules_from_ui()
            preview_list = self.file_manager.generate_preview()

            self._refresh_preview_table(mode="rename")
            self.execute_rename_btn.setEnabled(len(preview_list) > 0)
            self.execute_organize_btn.setEnabled(False)

            changed_count = sum(1 for original, new in preview_list if original != new)
            if changed_count > 0:
                self.append_log(f"生成重命名预览完成，共 {len(preview_list)} 个文件，其中 {changed_count} 个文件名有变化")
            else:
                self.append_log(f"生成重命名预览完成，共 {len(preview_list)} 个文件（当前规则下文件名无变化）")

            self.status_bar.showMessage(f"预览完成 - {len(preview_list)} 个文件")
            self.status_badge.setText("预览完成")
        except Exception as e:
            import traceback
            error_msg = f"生成重命名预览出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            self.status_badge.setText("错误")
            QMessageBox.critical(self, "错误", f"生成重命名预览时发生错误:\n{str(e)}")

    def _preview_organize(self):
        try:
            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件")
                return

            self.append_log("正在生成整理预览...")
            self.status_badge.setText("处理中...")
            self._update_rules_from_ui()

            self._refresh_preview_table(mode="organize")
            self.execute_organize_btn.setEnabled(len(self.file_manager.files) > 0)
            self.execute_rename_btn.setEnabled(False)

            self.append_log(f"生成整理预览完成，共 {len(self.file_manager.files)} 个文件")
            self.status_bar.showMessage(f"预览完成 - {len(self.file_manager.files)} 个文件")
            self.status_badge.setText("预览完成")
        except Exception as e:
            import traceback
            error_msg = f"生成整理预览出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            self.status_badge.setText("错误")
            QMessageBox.critical(self, "错误", f"生成整理预览时发生错误:\n{str(e)}")

    def _execute_rename(self):
        try:
            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件并生成预览")
                self.append_log("警告: 没有文件可执行重命名，请先扫描文件")
                return

            reply = QMessageBox.question(
                self, "确认执行",
                f"确定要执行批量重命名操作吗？\n\n此操作可以通过撤销功能恢复。",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply != QMessageBox.Yes:
                self.append_log("用户取消了重命名操作")
                return

            self.append_log("正在执行重命名操作...")
            self.status_badge.setText("执行中...")
            self._update_rules_from_ui()
            result = self.file_manager.execute_rename()

            self._refresh_preview_table()
            self._update_stats(result)
            self._update_undo_button()

            self.status_bar.showMessage(f"重命名完成 - 成功: {result.success}, 跳过: {result.skipped}, 失败: {result.failed}")
            self.status_badge.setText("已完成")

            QMessageBox.information(
                self, "操作完成",
                f"重命名操作完成！\n\n成功: {result.success}\n跳过: {result.skipped}\n失败: {result.failed}"
            )
        except Exception as e:
            import traceback
            error_msg = f"执行重命名出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            self.status_badge.setText("错误")
            QMessageBox.critical(self, "错误", f"执行重命名时发生错误:\n{str(e)}")

    def _execute_organize(self):
        try:
            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件并生成预览")
                return

            reply = QMessageBox.question(
                self, "确认执行",
                f"确定要执行文件整理操作吗？\n\n文件将被移动到对应的子文件夹。\n此操作可以通过撤销功能恢复。",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply != QMessageBox.Yes:
                return

            self.append_log("正在执行整理操作...")
            self.status_badge.setText("执行中...")
            self._update_rules_from_ui()
            result = self.file_manager.execute_organize()

            self._refresh_preview_table()
            self._update_stats(result)
            self._update_undo_button()

            self.status_bar.showMessage(f"整理完成 - 成功: {result.success}, 跳过: {result.skipped}, 失败: {result.failed}")
            self.status_badge.setText("已完成")

            QMessageBox.information(
                self, "操作完成",
                f"整理操作完成！\n\n成功: {result.success}\n跳过: {result.skipped}\n失败: {result.failed}"
            )
        except Exception as e:
            import traceback
            error_msg = f"执行整理出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            self.status_badge.setText("错误")
            QMessageBox.critical(self, "错误", f"执行整理时发生错误:\n{str(e)}")

    def _undo_operation(self):
        if not self.file_manager.can_undo():
            QMessageBox.information(self, "提示", "没有可撤销的操作")
            return

        reply = QMessageBox.question(
            self, "确认撤销",
            "确定要撤销最近一次批量操作吗？\n\n文件将恢复到原来的位置和名称。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        result = self.file_manager.undo_last_operation()
        self._update_stats(result)
        self._update_undo_button()

        if result.success > 0:
            QMessageBox.information(
                self, "撤销完成",
                f"撤销操作完成！\n\n成功: {result.success}\n跳过: {result.skipped}\n失败: {result.failed}"
            )

    def _update_stats(self, result):
        self.success_count += result.success
        self.skipped_count += result.skipped
        self.failed_count += result.failed
        
        self.success_stat.setText(f"成功: {self.success_count}")
        self.skipped_stat.setText(f"跳过: {self.skipped_count}")
        self.failed_stat.setText(f"失败: {self.failed_count}")

    def _update_undo_button(self):
        self.undo_btn.setEnabled(self.file_manager.can_undo())

    def _clear_log(self):
        self.log_text.clear()
        self.success_count = 0
        self.skipped_count = 0
        self.failed_count = 0
        self.success_stat.setText("成功: 0")
        self.skipped_stat.setText("跳过: 0")
        self.failed_stat.setText("失败: 0")

    def append_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _save_config(self):
        config = self.config_manager

        config.set("last_folder", self.folder_path_edit.text())

        rename_rules = {
            "prefix": self.prefix_edit.text(),
            "suffix": self.suffix_edit.text(),
            "start_number": self.start_number_spin.value(),
            "number_padding": self.number_padding_spin.value() if self.enable_number_check.isChecked() else 0,
            "date_format": "%Y%m%d",
            "replace_old": self.replace_old_edit.text(),
            "replace_new": self.replace_new_edit.text(),
            "include_extension": self.include_extension_check.isChecked()
        }
        config.set_rename_rules(rename_rules)

        organize_mode = "type" if self.organize_by_type_radio.isChecked() else "date"
        type_groups = {}
        type_groups_text = self.type_groups_text.toPlainText().strip()
        if type_groups_text:
            for line in type_groups_text.split("\n"):
                line = line.strip()
                if ":" in line:
                    folder_name, exts_str = line.split(":", 1)
                    folder_name = folder_name.strip()
                    exts = [e.strip() for e in exts_str.split(",") if e.strip()]
                    if folder_name and exts:
                        type_groups[folder_name] = exts

        organize_rules = {
            "mode": organize_mode,
            "type_groups": type_groups if type_groups else self.config_manager.get("organize_rules.type_groups", {}),
            "date_format": self.date_format_combo.currentText()
        }
        config.set_organize_rules(organize_rules)

        if self.conflict_skip_radio.isChecked():
            conflict = "skip"
        elif self.conflict_overwrite_radio.isChecked():
            conflict = "overwrite"
        else:
            conflict = "auto_rename"
        config.set_conflict_handling(conflict)

        config.set_window_geometry(
            self.width(), self.height(),
            self.x(), self.y()
        )

    def closeEvent(self, event):
        self._save_config()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#F1F5F9"))
    palette.setColor(QPalette.WindowText, QColor("#1E293B"))
    palette.setColor(QPalette.Base, QColor("#FFFFFF"))
    palette.setColor(QPalette.AlternateBase, QColor("#F8FAFC"))
    palette.setColor(QPalette.ToolTipBase, QColor("#FFFFFF"))
    palette.setColor(QPalette.ToolTipText, QColor("#1E293B"))
    palette.setColor(QPalette.Text, QColor("#1E293B"))
    palette.setColor(QPalette.Button, QColor("#F1F5F9"))
    palette.setColor(QPalette.ButtonText, QColor("#1E293B"))
    palette.setColor(QPalette.BrightText, QColor("#FFFFFF"))
    palette.setColor(QPalette.Highlight, QColor("#2563EB"))
    palette.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(palette)

    window = FileRenamerApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
