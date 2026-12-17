"""Inicio automático con Windows para PDC Remote Support."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from winreg import HKEY_CURRENT_USER, OpenKey, SetValueEx, CloseKey, DeleteValue, KEY_SET_VALUE

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME_REG = "PDCRemoteSupport"


def _get_executable_path() -> str:
    if getattr(sys, "frozen", False):
        return sys.executable
    return f'"{sys.executable}" "{Path(__file__).resolve().parent.parent / "pdc_remote_support.py"}"'


def is_enabled() -> bool:
    try:
        key = OpenKey(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_SET_VALUE)
        try:
            import winreg
            val, _ = winreg.QueryValueEx(key, APP_NAME_REG)
            return bool(val)
        except FileNotFoundError:
            return False
        finally:
            CloseKey(key)
    except Exception:
        return False


def enable() -> bool:
    try:
        key = OpenKey(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_SET_VALUE)
        try:
            import winreg
            SetValueEx(key, APP_NAME_REG, 0, winreg.REG_SZ, _get_executable_path())
            return True
        finally:
            CloseKey(key)
    except Exception as exc:
        print(f"[AUTOSTART] No se pudo habilitar: {exc}")
        return False


def disable() -> bool:
    try:
        key = OpenKey(HKEY_CURRENT_USER, RUN_KEY, 0, KEY_SET_VALUE)
        try:
            import winreg
            DeleteValue(key, APP_NAME_REG)
            return True
        except FileNotFoundError:
            return True
        finally:
            CloseKey(key)
    except Exception as exc:
        print(f"[AUTOSTART] No se pudo deshabilitar: {exc}")
        return False
