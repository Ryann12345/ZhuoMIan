import os
import shutil
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class ConflictMode(Enum):
    SKIP = "skip"
    OVERWRITE = "overwrite"
    AUTO_RENAME = "auto_rename"


@dataclass
class FileItem:
    original_path: str
    original_name: str
    extension: str
    size: int
    modified_time: datetime
    new_name: str = ""
    new_path: str = ""
    status: str = "pending"


@dataclass
class OperationResult:
    success: int = 0
    skipped: int = 0
    failed: int = 0
    operations: List[Tuple[str, str, str]] = None

    def __post_init__(self):
        if self.operations is None:
            self.operations = []


class RenameRules:
    def __init__(self):
        self.prefix = ""
        self.suffix = ""
        self.start_number = 1
        self.number_padding = 2
        self.date_format = "%Y%m%d"
        self.replace_old = ""
        self.replace_new = ""
        self.include_extension = False

    def apply(self, filename: str, extension: str, index: int = 0) -> str:
        base_name = filename
        if not self.include_extension and extension:
            base_name = filename[:-len(extension)]

        if self.replace_old:
            base_name = base_name.replace(self.replace_old, self.replace_new)

        new_name = base_name

        if self.prefix:
            new_name = self.prefix + new_name

        if self.suffix:
            new_name = new_name + self.suffix

        if self.number_padding > 0:
            number_str = str(self.start_number + index).zfill(self.number_padding)
            new_name = new_name + number_str

        if not self.include_extension and extension:
            new_name = new_name + extension

        return new_name


class OrganizeRules:
    def __init__(self):
        self.mode = "type"
        self.type_groups = {
            "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"],
            "文档": [".doc", ".docx", ".pdf", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
            "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
            "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg"],
            "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"]
        }
        self.date_format = "%Y-%m"

    def get_target_folder(self, file_item: FileItem) -> str:
        try:
            if self.mode == "type":
                return self._get_type_folder(file_item.extension.lower())
            elif self.mode == "date":
                return file_item.modified_time.strftime(self.date_format)
            return ""
        except Exception as e:
            return f"错误: {str(e)}"

    def _get_type_folder(self, extension: str) -> str:
        try:
            if not isinstance(self.type_groups, dict) or not self.type_groups:
                return "其他"

            for folder_name, extensions in self.type_groups.items():
                if isinstance(extensions, list) and extension in extensions:
                    return folder_name
            return "其他"
        except Exception as e:
            return f"错误: {str(e)}"


class FileOperationManager:
    def __init__(self):
        self.current_folder = ""
        self.files: List[FileItem] = []
        self.last_operations: List[Tuple[str, str]] = []
        self.log_callback: Optional[Callable[[str], None]] = None
        self.rename_rules = RenameRules()
        self.organize_rules = OrganizeRules()
        self.conflict_mode = ConflictMode.SKIP

    def set_log_callback(self, callback: Callable[[str], None]):
        self.log_callback = callback

    def _log(self, message: str):
        if self.log_callback:
            self.log_callback(message)

    def scan_folder(self, folder_path: str, recursive: bool = False) -> List[FileItem]:
        self.current_folder = folder_path
        self.files = []

        if not os.path.exists(folder_path):
            self._log(f"文件夹不存在: {folder_path}")
            return []

        try:
            if recursive:
                for root, dirs, files in os.walk(folder_path):
                    for filename in files:
                        file_path = os.path.join(root, filename)
                        self._add_file_item(file_path)
            else:
                for filename in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, filename)
                    if os.path.isfile(file_path):
                        self._add_file_item(file_path)

            self._log(f"扫描完成，共找到 {len(self.files)} 个文件")
            return self.files

        except Exception as e:
            self._log(f"扫描文件夹出错: {str(e)}")
            return []

    def _add_file_item(self, file_path: str):
        try:
            stat = os.stat(file_path)
            name, ext = os.path.splitext(os.path.basename(file_path))
            file_item = FileItem(
                original_path=file_path,
                original_name=os.path.basename(file_path),
                extension=ext,
                size=stat.st_size,
                modified_time=datetime.fromtimestamp(stat.st_mtime)
            )
            self.files.append(file_item)
        except Exception as e:
            self._log(f"无法读取文件信息: {file_path} - {str(e)}")

    def generate_preview(self) -> List[Tuple[str, str]]:
        preview_list = []
        for i, file_item in enumerate(self.files):
            new_name = self.rename_rules.apply(
                file_item.original_name,
                file_item.extension,
                i
            )
            file_item.new_name = new_name
            preview_list.append((file_item.original_name, new_name))
        return preview_list

    def execute_rename(self) -> OperationResult:
        result = OperationResult()
        self.last_operations = []

        if not self.files:
            self._log("没有文件需要重命名")
            return result

        self._log("开始执行重命名操作...")

        for i, file_item in enumerate(self.files):
            if not file_item.new_name:
                file_item.new_name = self.rename_rules.apply(
                    file_item.original_name,
                    file_item.extension,
                    i
                )

            new_path = os.path.join(
                os.path.dirname(file_item.original_path),
                file_item.new_name
            )

            file_item.new_path = new_path

            try:
                if file_item.original_path == new_path:
                    file_item.status = "skipped"
                    result.skipped += 1
                    continue

                if os.path.exists(new_path):
                    new_path = self._handle_conflict(new_path, file_item)
                    if new_path is None:
                        file_item.status = "skipped"
                        result.skipped += 1
                        self._log(f"跳过 (重名): {file_item.original_name}")
                        continue

                os.rename(file_item.original_path, new_path)
                self.last_operations.append((new_path, file_item.original_path))
                file_item.status = "success"
                result.success += 1
                result.operations.append(("rename", file_item.original_path, new_path))
                self._log(f"成功: {file_item.original_name} -> {file_item.new_name}")

            except Exception as e:
                file_item.status = "failed"
                result.failed += 1
                self._log(f"失败: {file_item.original_name} - {str(e)}")

        self._log(f"重命名完成: 成功 {result.success}, 跳过 {result.skipped}, 失败 {result.failed}")
        return result

    def _handle_conflict(self, target_path: str, file_item: FileItem) -> Optional[str]:
        if self.conflict_mode == ConflictMode.SKIP:
            return None
        elif self.conflict_mode == ConflictMode.OVERWRITE:
            if os.path.exists(target_path):
                os.remove(target_path)
            return target_path
        elif self.conflict_mode == ConflictMode.AUTO_RENAME:
            return self._generate_unique_name(target_path)
        return None

    def _generate_unique_name(self, path: str) -> str:
        if not os.path.exists(path):
            return path

        dir_name, base_name = os.path.split(path)
        name, ext = os.path.splitext(base_name)
        counter = 1

        while True:
            new_name = f"{name}_{counter}{ext}"
            new_path = os.path.join(dir_name, new_name)
            if not os.path.exists(new_path):
                return new_path
            counter += 1

    def execute_organize(self) -> OperationResult:
        result = OperationResult()
        self.last_operations = []

        if not self.files:
            self._log("没有文件需要整理")
            return result

        self._log("开始执行整理操作...")

        for file_item in self.files:
            target_folder = self.organize_rules.get_target_folder(file_item)
            if not target_folder:
                file_item.status = "skipped"
                result.skipped += 1
                continue

            target_dir = os.path.join(self.current_folder, target_folder)
            if not os.path.exists(target_dir):
                os.makedirs(target_dir)
                self._log(f"创建文件夹: {target_folder}")

            target_path = os.path.join(target_dir, file_item.original_name)

            try:
                if file_item.original_path == target_path:
                    file_item.status = "skipped"
                    result.skipped += 1
                    continue

                if os.path.exists(target_path):
                    target_path = self._handle_conflict(target_path, file_item)
                    if target_path is None:
                        file_item.status = "skipped"
                        result.skipped += 1
                        self._log(f"跳过 (重名): {file_item.original_name}")
                        continue

                shutil.move(file_item.original_path, target_path)
                self.last_operations.append((target_path, file_item.original_path))
                file_item.status = "success"
                result.success += 1
                result.operations.append(("move", file_item.original_path, target_path))
                self._log(f"成功移动: {file_item.original_name} -> {target_folder}")

            except Exception as e:
                file_item.status = "failed"
                result.failed += 1
                self._log(f"失败: {file_item.original_name} - {str(e)}")

        self._log(f"整理完成: 成功 {result.success}, 跳过 {result.skipped}, 失败 {result.failed}")
        return result

    def undo_last_operation(self) -> OperationResult:
        result = OperationResult()

        if not self.last_operations:
            self._log("没有可撤销的操作")
            return result

        self._log("开始撤销操作...")

        for new_path, original_path in reversed(self.last_operations):
            try:
                if os.path.exists(new_path):
                    os.rename(new_path, original_path)
                    result.success += 1
                    self._log(f"撤销成功: {os.path.basename(new_path)} -> {os.path.basename(original_path)}")
                else:
                    result.skipped += 1
                    self._log(f"跳过 (文件不存在): {new_path}")
            except Exception as e:
                result.failed += 1
                self._log(f"撤销失败: {new_path} - {str(e)}")

        self._log(f"撤销完成: 成功 {result.success}, 跳过 {result.skipped}, 失败 {result.failed}")
        self.last_operations = []
        return result

    def can_undo(self) -> bool:
        return len(self.last_operations) > 0
