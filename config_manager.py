import json
import os
from datetime import datetime
from typing import Dict, Any, Optional


class ConfigManager:
    def __init__(self, config_file: str = "file_renamer_config.json"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._get_default_config()
        return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        return {
            "last_folder": "",
            "rename_rules": {
                "prefix": "",
                "suffix": "",
                "start_number": 1,
                "number_padding": 2,
                "date_format": "%Y%m%d",
                "replace_old": "",
                "replace_new": "",
                "include_extension": False
            },
            "organize_rules": {
                "mode": "type",
                "type_groups": {
                    "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"],
                    "文档": [".doc", ".docx", ".pdf", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
                    "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
                    "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg"],
                    "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz"]
                },
                "date_format": "%Y-%m"
            },
            "conflict_handling": "skip",
            "window_geometry": {
                "width": 1200,
                "height": 800,
                "x": 100,
                "y": 100
            }
        }

    def save_config(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any):
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save_config()

    def set_rename_rules(self, rules: Dict[str, Any]):
        self.config["rename_rules"].update(rules)
        self.save_config()

    def set_organize_rules(self, rules: Dict[str, Any]):
        self.config["organize_rules"].update(rules)
        self.save_config()

    def set_conflict_handling(self, mode: str):
        self.config["conflict_handling"] = mode
        self.save_config()

    def set_last_folder(self, folder: str):
        self.config["last_folder"] = folder
        self.save_config()

    def set_window_geometry(self, width: int, height: int, x: int, y: int):
        self.config["window_geometry"] = {
            "width": width,
            "height": height,
            "x": x,
            "y": y
        }
        self.save_config()
