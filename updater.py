import json
import os
import subprocess
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path
from typing import Optional, Tuple

from config import APP_VERSION, APP_NAME
from logger import LOGGER


UPDATE_CHECK_URL = os.environ.get("PDC_UPDATE_URL", "https://api.github.com/repos/PDC-Solutions/PDC-Remote-Support/releases/latest")
CURRENT_VERSION = APP_VERSION


def parse_version(version: str) -> Tuple[int, ...]:
    try:
        return tuple(map(int, version.lstrip("v").split(".")))
    except Exception:
        return (0, 0, 0)


def check_for_update() -> Optional[dict]:
    try:
        req = urllib.request.Request(UPDATE_CHECK_URL, headers={"User-Agent": f"{APP_NAME}/{CURRENT_VERSION}"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
        
        latest_version = data.get("tag_name", "").lstrip("v")
        if parse_version(latest_version) > parse_version(CURRENT_VERSION):
            assets = data.get("assets", [])
            installer_asset = next((a for a in assets if a["name"].endswith(".exe") and "installer" in a["name"].lower()), None)
            if installer_asset:
                return {
                    "version": latest_version,
                    "url": installer_asset["browser_download_url"],
                    "notes": data.get("body", ""),
                }
    except Exception as e:
        LOGGER.warning(f"Error verificando actualizaciones: {e}")
    return None


def download_update(url: str, progress_callback=None) -> Optional[Path]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{APP_NAME}/{CURRENT_VERSION}"})
        with urllib.request.urlopen(req, timeout=30) as response:
            total = int(response.headers.get("Content-Length", 0))
            downloaded = 0
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".exe") as f:
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total > 0:
                        progress_callback(downloaded, total)
                return Path(f.name)
    except Exception as e:
        LOGGER.error(f"Error descargando actualización: {e}")
    return None


def install_update(installer_path: Path) -> bool:
    try:
        if getattr(sys, "frozen", False):
            current_exe = Path(sys.executable)
            backup_exe = current_exe.with_suffix(".exe.backup")
            
            import shutil
            shutil.copy2(current_exe, backup_exe)
            
            subprocess.Popen([str(installer_path), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], 
                           cwd=str(installer_path.parent))
            return True
    except Exception as e:
        LOGGER.error(f"Error instalando actualización: {e}")
    return False


class UpdateChecker:
    def __init__(self, callback=None):
        self.callback = callback
        self._thread: Optional[threading.Thread] = None
    
    def check_async(self):
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run_check, daemon=True)
        self._thread.start()
    
    def _run_check(self):
        update = check_for_update()
        if update and self.callback:
            self.callback(update)
    
    def check_and_prompt(self, parent) -> bool:
        update = check_for_update()
        if not update:
            return False
        
        import tkinter as tk
        from tkinter import messagebox
        
        msg = f"Hay una nueva versión disponible: v{update['version']}\n\n"
        if update["notes"]:
            msg += f"Cambios:\n{update['notes'][:500]}\n\n"
        msg += "¿Deseas descargar e instalar la actualización ahora?"
        
        if messagebox.askyesno("Actualización disponible", msg, parent=parent):
            self._download_and_install(update, parent)
            return True
        return False
    
    def _download_and_install(self, update: dict, parent):
        import tkinter as tk
        from tkinter import ttk, messagebox
        
        progress_win = tk.Toplevel(parent)
        progress_win.title("Descargando actualización")
        progress_win.geometry("400x120")
        progress_win.resizable(False, False)
        progress_win.transient(parent)
        progress_win.grab_set()
        
        tk.Label(progress_win, text=f"Descargando v{update['version']}...", font=("Segoe UI", 10)).pack(pady=15)
        
        progress = ttk.Progressbar(progress_win, mode="determinate")
        progress.pack(fill="x", padx=20, pady=10)
        
        status = tk.Label(progress_win, text="Iniciando...", font=("Segoe UI", 9))
        status.pack(pady=5)
        
        def update_progress(downloaded, total):
            progress["maximum"] = total
            progress["value"] = downloaded
            status.config(text=f"{downloaded / 1024 / 1024:.1f} MB / {total / 1024 / 1024:.1f} MB")
            progress_win.update_idletasks()
        
        def do_download():
            path = download_update(update["url"], update_progress)
            progress_win.after(0, lambda: self._finish_download(path, progress_win))
        
        threading.Thread(target=do_download, daemon=True).start()
    
    def _finish_download(self, path: Optional[Path], progress_win):
        import tkinter as tk
        from tkinter import messagebox
        
        progress_win.destroy()
        
        if path and install_update(path):
            messagebox.showinfo("Actualización", "La actualización se ha iniciado. La aplicación se cerrará para completar la instalación.")
            sys.exit(0)
        else:
            messagebox.showerror("Error", "No se pudo descargar o instalar la actualización.")


def check_update_now(parent=None) -> bool:
    checker = UpdateChecker()
    return checker.check_and_prompt(parent) if parent else checker.check_async()