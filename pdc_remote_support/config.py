"""Configuración centralizada de PDC Remote Support."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict

APP_NAME = "PDC Remote Support"
APP_VERSION = "2.0.0-dev"
COMPANY = "PDC Solutions"
AUTHOR = "ING. Harry Vásquez"

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "PDC Remote Support"
CONFIG_FILE = CONFIG_DIR / "config.json"
ASSETS_DIR = BASE_DIR / "pdc_remote_support" / "ui" / "assets"
LOGO_PATH = ASSETS_DIR / "pdc_logo.png"

DEFAULT_CONFIG: Dict[str, Any] = {
    "theme": "dark",
    "language": "es",
    "auto_start": False,
    "minimize_to_tray": True,
    "close_to_tray": True,
    "server_host": "127.0.0.1",
    "server_port": 8443,
    "local_mode": True,
    "machine_id": "",
    "session_indicator": True,
    "file_transfer_enabled": True,
    "audit_enabled": True,
}


def ensure_config_dir() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> Dict[str, Any]:
    ensure_config_dir()
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            cfg = dict(DEFAULT_CONFIG)
            cfg.update(data)
            return cfg
        except (json.JSONDecodeError, OSError):
            return dict(DEFAULT_CONFIG)
    return dict(DEFAULT_CONFIG)


def save_config(cfg: Dict[str, Any]) -> None:
    ensure_config_dir()
    with CONFIG_FILE.open("w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)


def get_config(key: str, default: Any = None) -> Any:
    return load_config().get(key, default)


def set_config(key: str, value: Any) -> None:
    cfg = load_config()
    cfg[key] = value
    save_config(cfg)
