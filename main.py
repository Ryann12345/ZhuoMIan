import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QCheckBox, QSpinBox, QComboBox,
    QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QSplitter,
    QTextEdit, QMessageBox, QFileDialog, QTabWidget, QFrame, QStatusBar,
    QRadioButton, QButtonGroup, QDesktopWidget
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QRect
from PyQt5.QtGui import QFont

from config_manager import ConfigManager
from file_operations import FileOperationManager, ConflictMode


class FileRenamerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.file_manager = FileOperationManager()
        self.file_manager.set_log_callback(self.append_log)
        self._init_ui()
        self._load_config()
        self._connect_signals()
        self._show_and_activate()

    def _init_ui(self):
        self.setWindowTitle("文件批量重命名与整理助手")
        self.setMinimumSize(1200, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)

        top_layout = QHBoxLayout()
        folder_group = QGroupBox("文件夹选择")
        folder_layout = QHBoxLayout(folder_group)
        folder_layout.setSpacing(10)

        self.folder_path_edit = QLineEdit()
        self.folder_path_edit.setPlaceholderText("请选择或输入文件夹路径...")
        self.folder_path_edit.setMinimumWidth(400)

        self.select_folder_btn = QPushButton("选择文件夹")
        self.scan_btn = QPushButton("扫描文件")
        self.scan_btn.setEnabled(False)

        self.recursive_check = QCheckBox("包含子文件夹")

        folder_layout.addWidget(self.folder_path_edit)
        folder_layout.addWidget(self.select_folder_btn)
        folder_layout.addWidget(self.scan_btn)
        folder_layout.addWidget(self.recursive_check)
        folder_layout.addStretch()

        top_layout.addWidget(folder_group)
        main_layout.addLayout(top_layout)

        splitter = QSplitter(Qt.Vertical)

        tab_widget = QTabWidget()

        rename_tab = QWidget()
        rename_layout = QVBoxLayout(rename_tab)
        rename_layout.setSpacing(10)

        rules_group = QGroupBox("重命名规则")
        rules_layout = QVBoxLayout(rules_group)
        rules_layout.setSpacing(10)

        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(20)

        prefix_group = QGroupBox("添加前缀")
        prefix_layout = QHBoxLayout(prefix_group)
        self.prefix_edit = QLineEdit()
        self.prefix_edit.setPlaceholderText("例如: 图片_")
        prefix_layout.addWidget(self.prefix_edit)
        row1_layout.addWidget(prefix_group)

        suffix_group = QGroupBox("添加后缀")
        suffix_layout = QHBoxLayout(suffix_group)
        self.suffix_edit = QLineEdit()
        self.suffix_edit.setPlaceholderText("例如: _备份")
        suffix_layout.addWidget(self.suffix_edit)
        row1_layout.addWidget(suffix_group)

        rules_layout.addLayout(row1_layout)

        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(20)

        number_group = QGroupBox("添加序号")
        number_layout = QHBoxLayout(number_group)

        self.enable_number_check = QCheckBox("启用序号")
        number_layout.addWidget(self.enable_number_check)

        number_layout.addWidget(QLabel("起始:"))
        self.start_number_spin = QSpinBox()
        self.start_number_spin.setRange(0, 999999)
        self.start_number_spin.setValue(1)
        self.start_number_spin.setEnabled(False)
        number_layout.addWidget(self.start_number_spin)

        number_layout.addWidget(QLabel("位数:"))
        self.number_padding_spin = QSpinBox()
        self.number_padding_spin.setRange(0, 10)
        self.number_padding_spin.setValue(2)
        self.number_padding_spin.setSpecialValueText("不启用")
        self.number_padding_spin.setEnabled(False)
        number_layout.addWidget(self.number_padding_spin)

        number_layout.addStretch()
        row2_layout.addWidget(number_group)

        replace_group = QGroupBox("替换字符")
        replace_layout = QHBoxLayout(replace_group)

        replace_layout.addWidget(QLabel("查找:"))
        self.replace_old_edit = QLineEdit()
        self.replace_old_edit.setPlaceholderText("旧字符")
        replace_layout.addWidget(self.replace_old_edit)

        replace_layout.addWidget(QLabel("替换为:"))
        self.replace_new_edit = QLineEdit()
        self.replace_new_edit.setPlaceholderText("新字符")
        replace_layout.addWidget(self.replace_new_edit)

        row2_layout.addWidget(replace_group)
        rules_layout.addLayout(row2_layout)

        row3_layout = QHBoxLayout()
        row3_layout.setSpacing(20)

        options_group = QGroupBox("选项")
        options_layout = QHBoxLayout(options_group)
        self.include_extension_check = QCheckBox("替换/修改包含文件扩展名")
        options_layout.addWidget(self.include_extension_check)
        options_layout.addStretch()
        row3_layout.addWidget(options_group)

        rules_layout.addLayout(row3_layout)
        rename_layout.addWidget(rules_group)

        action_layout = QHBoxLayout()
        self.preview_rename_btn = QPushButton("生成重命名预览")
        self.preview_rename_btn.setEnabled(False)
        self.execute_rename_btn = QPushButton("执行重命名")
        self.execute_rename_btn.setEnabled(False)
        action_layout.addWidget(self.preview_rename_btn)
        action_layout.addWidget(self.execute_rename_btn)
        action_layout.addStretch()
        rename_layout.addLayout(action_layout)

        tab_widget.addTab(rename_tab, "批量重命名")

        organize_tab = QWidget()
        organize_layout = QVBoxLayout(organize_tab)
        organize_layout.setSpacing(10)

        organize_rules_group = QGroupBox("整理规则")
        organize_rules_layout = QVBoxLayout(organize_rules_group)

        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(30)

        self.organize_by_type_radio = QRadioButton("按文件类型分类")
        self.organize_by_date_radio = QRadioButton("按修改日期分类")
        self.organize_mode_group = QButtonGroup()
        self.organize_mode_group.addButton(self.organize_by_type_radio)
        self.organize_mode_group.addButton(self.organize_by_date_radio)
        self.organize_by_type_radio.setChecked(True)

        mode_layout.addWidget(self.organize_by_type_radio)
        mode_layout.addWidget(self.organize_by_date_radio)

        date_format_layout = QHBoxLayout()
        date_format_layout.addWidget(QLabel("日期格式:"))
        self.date_format_combo = QComboBox()
        self.date_format_combo.addItems(["%Y-%m", "%Y-%m-%d", "%Y", "%Y年%m月"])
        self.date_format_combo.setEnabled(False)
        date_format_layout.addWidget(self.date_format_combo)
        date_format_layout.addStretch()

        mode_layout.addLayout(date_format_layout)
        mode_layout.addStretch()
        organize_rules_layout.addLayout(mode_layout)

        type_groups_label = QLabel("预设分类 (文件夹名: 扩展名列表)")
        type_groups_label.setStyleSheet("font-weight: bold;")
        organize_rules_layout.addWidget(type_groups_label)

        self.type_groups_text = QTextEdit()
        self.type_groups_text.setPlaceholderText(
            "图片: .jpg, .jpeg, .png, .gif\n文档: .doc, .docx, .pdf, .txt\n视频: .mp4, .avi, .mkv\n音频: .mp3, .wav, .flac\n压缩包: .zip, .rar, .7z"
        )
        self.type_groups_text.setMaximumHeight(150)
        organize_rules_layout.addWidget(self.type_groups_text)

        organize_layout.addWidget(organize_rules_group)

        organize_action_layout = QHBoxLayout()
        self.preview_organize_btn = QPushButton("生成整理预览")
        self.preview_organize_btn.setEnabled(False)
        self.execute_organize_btn = QPushButton("执行整理")
        self.execute_organize_btn.setEnabled(False)
        organize_action_layout.addWidget(self.preview_organize_btn)
        organize_action_layout.addWidget(self.execute_organize_btn)
        organize_action_layout.addStretch()
        organize_layout.addLayout(organize_action_layout)

        tab_widget.addTab(organize_tab, "自动整理")

        conflict_group = QGroupBox("重名文件处理方式")
        conflict_layout = QHBoxLayout(conflict_group)
        conflict_layout.setSpacing(30)

        self.conflict_skip_radio = QRadioButton("跳过")
        self.conflict_overwrite_radio = QRadioButton("覆盖")
        self.conflict_auto_radio = QRadioButton("自动重命名 (添加序号)")
        self.conflict_auto_radio.setChecked(True)

        self.conflict_group = QButtonGroup()
        self.conflict_group.addButton(self.conflict_skip_radio)
        self.conflict_group.addButton(self.conflict_overwrite_radio)
        self.conflict_group.addButton(self.conflict_auto_radio)

        conflict_layout.addWidget(self.conflict_skip_radio)
        conflict_layout.addWidget(self.conflict_overwrite_radio)
        conflict_layout.addWidget(self.conflict_auto_radio)
        conflict_layout.addStretch()

        top_splitter_widget = QWidget()
        top_splitter_layout = QVBoxLayout(top_splitter_widget)
        top_splitter_layout.addWidget(tab_widget)
        top_splitter_layout.addWidget(conflict_group)

        splitter.addWidget(top_splitter_widget)

        preview_group = QGroupBox("文件预览列表")
        preview_layout = QVBoxLayout(preview_group)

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

        preview_layout.addWidget(self.preview_table)
        splitter.addWidget(preview_group)

        log_group = QGroupBox("操作日志")
        log_layout = QVBoxLayout(log_group)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        self.log_text.setFont(QFont("Consolas", 9))

        stats_layout = QHBoxLayout()
        self.stats_label = QLabel("成功: 0 | 跳过: 0 | 失败: 0")
        self.stats_label.setStyleSheet("font-weight: bold; color: #555;")

        self.undo_btn = QPushButton("撤销最近操作")
        self.undo_btn.setEnabled(False)
        self.clear_log_btn = QPushButton("清空日志")

        stats_layout.addWidget(self.stats_label)
        stats_layout.addStretch()
        stats_layout.addWidget(self.undo_btn)
        stats_layout.addWidget(self.clear_log_btn)

        log_layout.addLayout(stats_layout)
        log_layout.addWidget(self.log_text)
        splitter.addWidget(log_group)

        splitter.setSizes([400, 300, 150])
        main_layout.addWidget(splitter)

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
                self.resize(1200, 800)
                return

            screen_geometry = desktop.availableGeometry(desktop.primaryScreen())

            default_width = 1200
            default_height = 800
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
            self.resize(1200, 800)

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
            self.status_bar.showMessage(f"文件夹已选择: {path}")
        else:
            self.status_bar.showMessage("就绪 - 请选择有效的文件夹")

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
            else:
                self.append_log(f"扫描完成: 共找到 {len(files)} 个文件")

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
                        new_name_item.setForeground(Qt.darkGreen)
                    self.preview_table.setItem(row, 2, new_name_item)
                elif mode == "organize":
                    try:
                        target_folder = self.file_manager.organize_rules.get_target_folder(file_item)
                        folder_item = QTableWidgetItem(target_folder)
                        folder_item.setForeground(Qt.darkBlue)
                        self.preview_table.setItem(row, 2, folder_item)
                    except Exception as e:
                        self.preview_table.setItem(row, 2, QTableWidgetItem(f"错误: {str(e)}"))
                else:
                    self.preview_table.setItem(row, 2, QTableWidgetItem("-"))

                status_item = QTableWidgetItem(file_item.status)
                if file_item.status == "success":
                    status_item.setForeground(Qt.darkGreen)
                elif file_item.status == "skipped":
                    status_item.setForeground(Qt.darkYellow)
                elif file_item.status == "failed":
                    status_item.setForeground(Qt.red)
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

            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件")
                self.append_log("警告: 没有文件可预览，请先扫描文件")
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
        except Exception as e:
            import traceback
            error_msg = f"生成重命名预览出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
            QMessageBox.critical(self, "错误", f"生成重命名预览时发生错误:\n{str(e)}")

    def _preview_organize(self):
        try:
            if not self.file_manager.files:
                QMessageBox.warning(self, "警告", "请先扫描文件")
                return

            self.append_log("正在生成整理预览...")
            self._update_rules_from_ui()

            self._refresh_preview_table(mode="organize")
            self.execute_organize_btn.setEnabled(len(self.file_manager.files) > 0)
            self.execute_rename_btn.setEnabled(False)

            self.append_log(f"生成整理预览完成，共 {len(self.file_manager.files)} 个文件")
            self.status_bar.showMessage(f"预览完成 - {len(self.file_manager.files)} 个文件")
        except Exception as e:
            import traceback
            error_msg = f"生成整理预览出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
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
            self._update_rules_from_ui()
            result = self.file_manager.execute_rename()

            self._refresh_preview_table()
            self._update_stats(result)
            self._update_undo_button()

            self.status_bar.showMessage(f"重命名完成 - 成功: {result.success}, 跳过: {result.skipped}, 失败: {result.failed}")

            QMessageBox.information(
                self, "操作完成",
                f"重命名操作完成！\n\n成功: {result.success}\n跳过: {result.skipped}\n失败: {result.failed}"
            )
        except Exception as e:
            import traceback
            error_msg = f"执行重命名出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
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
            self._update_rules_from_ui()
            result = self.file_manager.execute_organize()

            self._refresh_preview_table()
            self._update_stats(result)
            self._update_undo_button()

            QMessageBox.information(
                self, "操作完成",
                f"整理操作完成！\n\n成功: {result.success}\n跳过: {result.skipped}\n失败: {result.failed}"
            )
        except Exception as e:
            import traceback
            error_msg = f"执行整理出错: {str(e)}\n{traceback.format_exc()}"
            self.append_log(error_msg)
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
        current_text = self.stats_label.text()
        try:
            parts = current_text.split("|")
            success = int(parts[0].split(":")[1].strip())
            skipped = int(parts[1].split(":")[1].strip())
            failed = int(parts[2].split(":")[1].strip())
            success += result.success
            skipped += result.skipped
            failed += result.failed
        except:
            success = result.success
            skipped = result.skipped
            failed = result.failed

        self.stats_label.setText(f"成功: {success} | 跳过: {skipped} | 失败: {failed}")

    def _update_undo_button(self):
        self.undo_btn.setEnabled(self.file_manager.can_undo())

    def _clear_log(self):
        self.log_text.clear()
        self.stats_label.setText("成功: 0 | 跳过: 0 | 失败: 0")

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

    window = FileRenamerApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
