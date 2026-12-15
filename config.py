import json
import os
from pathlib import Path
from typing import Any, Dict


APP_NAME = "PDC Remote Support"
APP_VERSION = "1.0.0"
YEAR = "2026"
AUTHOR = "ING. Harry Vásquez"

CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "PDC Remote Support"
CONFIG_FILE = CONFIG_DIR / "config.json"


DEFAULT_CONFIG = {
    "rustdesk_path": None,
    "auto_launch": False,
    "minimized": False,
    "theme": "dark",
    "auto_start": False,
    "minimize_to_tray": True,
    "close_to_tray": True,
}


def load_config() -> Dict[str, Any]:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                return {**DEFAULT_CONFIG, **json.load(f)}
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_CONFIG.copy()


def save_config(config: Dict[str, Any]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_config_path(key: str) -> Any:
    return load_config().get(key, DEFAULT_CONFIG.get(key))


def set_config_path(key: str, value: Any) -> None:
    config = load_config()
    config[key] = value
    save_config(config)


THEMES = {
    "dark": {
        "bg_main": "#07101d",
        "bg_sidebar": "#061a3a",
        "bg_content": "#0b1119",
        "bg_card": "#111a25",
        "fg_primary": "white",
        "fg_secondary": "#80cfff",
        "fg_muted": "#89a4c6",
        "fg_accent": "#3abdf0",
        "fg_success": "#42d77d",
        "fg_warning": "#f4c04c",
        "fg_error": "#ff6b6b",
        "fg_border": "#24364b",
        "btn_bg": "#0b3f8f",
        "btn_hover": "#1266d4",
        "btn_primary": "#1266d4",
        "btn_primary_hover": "#1683ff",
    },
    "light": {
        "bg_main": "#f0f4f8",
        "bg_sidebar": "#e8edf3",
        "bg_content": "#ffffff",
        "bg_card": "#f8fafc",
        "fg_primary": "#1e293b",
        "fg_secondary": "#475569",
        "fg_muted": "#94a3b8",
        "fg_accent": "#0ea5e9",
        "fg_success": "#10b981",
        "fg_warning": "#f59e0b",
        "fg_error": "#ef4444",
        "fg_border": "#e2e8f0",
        "btn_bg": "#dbeafe",
        "btn_hover": "#bfdbfe",
        "btn_primary": "#2563eb",
        "btn_primary_hover": "#1d4ed8",
    },
}