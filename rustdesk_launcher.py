import os
import shutil
import subprocess
import sys
import winreg
from pathlib import Path
from typing import Optional, Tuple

from config import get_config_path, set_config_path


def find_rustdesk() -> Optional[Path]:
    saved = get_config_path("rustdesk_path")
    if saved:
        p = Path(saved)
        if p.exists():
            return p

    candidates = [
        Path(sys.executable).resolve().parent / "rustdesk.exe" if getattr(sys, "frozen", False) else Path(__file__).resolve().parent / "rustdesk.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "RustDesk" / "rustdesk.exe",
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "RustDesk" / "rustdesk.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "RustDesk" / "rustdesk.exe",
    ]

    which = shutil.which("rustdesk") or shutil.which("rustdesk.exe")
    if which:
        candidates.insert(0, Path(which))

    for path in candidates:
        if path and path.exists():
            return path

    reg_path = _find_via_registry()
    if reg_path:
        return reg_path

    return None


def _find_via_registry() -> Optional[Path]:
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall") as key:
            for i in range(winreg.QueryInfoKey(key)[0]):
                subkey_name = winreg.EnumKey(key, i)
                with winreg.OpenKey(key, subkey_name) as subkey:
                    try:
                        display_name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                        if "rustdesk" in display_name.lower():
                            install_location = winreg.QueryValueEx(subkey, "InstallLocation")[0]
                            exe = Path(install_location) / "rustdesk.exe"
                            if exe.exists():
                                return exe
                    except OSError:
                        continue
    except OSError:
        pass
    return None


def get_rustdesk_version(path: Path) -> Optional[str]:
    try:
        import win32api
        info = win32api.GetFileVersionInfo(str(path), "\\")
        ms = info["FileVersionMS"]
        ls = info["FileVersionLS"]
        return f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
    except Exception:
        return None


def is_rustdesk_running() -> bool:
    try:
        import psutil
        for proc in psutil.process_iter(["name"]):
            if proc.info["name"] and proc.info["name"].lower() == "rustdesk.exe":
                return True
    except Exception:
        pass
    return False


def launch_rustdesk(path: Optional[Path] = None) -> Tuple[bool, str]:
    if path is None:
        path = find_rustdesk()

    if not path or not path.exists():
        return False, "RustDesk no encontrado"

    if is_rustdesk_running():
        return False, "RustDesk ya está en ejecución"

    try:
        subprocess.Popen([str(path)], cwd=str(path.parent), creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        set_config_path("rustdesk_path", str(path))
        return True, "RustDesk iniciado correctamente"
    except OSError as e:
        return False, f"No se pudo iniciar RustDesk: {e}"


def set_rustdesk_path(path: Path) -> bool:
    if path.exists() and path.name.lower() == "rustdesk.exe":
        set_config_path("rustdesk_path", str(path))
        return True
    return False