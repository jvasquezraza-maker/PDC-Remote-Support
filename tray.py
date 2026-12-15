import sys
import threading
from pathlib import Path
from typing import Callable, Optional

import pystray
from PIL import Image, ImageDraw

from config import APP_NAME
from logger import LOGGER


class SystemTray:
    def __init__(
        self,
        show_callback: Callable[[], None],
        hide_callback: Callable[[], None],
        launch_callback: Callable[[], None],
        quit_callback: Callable[[], None],
    ):
        self.show_callback = show_callback
        self.hide_callback = hide_callback
        self.launch_callback = launch_callback
        self.quit_callback = quit_callback
        self.icon: Optional[pystray.Icon] = None
        self._thread: Optional[threading.Thread] = None

    def _create_image(self) -> Image.Image:
        base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        logo_path = base_dir / "assets" / "pdc_logo.png"
        if logo_path.exists():
            try:
                img = Image.open(logo_path)
                img = img.resize((64, 64), Image.Resampling.LANCZOS)
                return img.convert("RGBA")
            except Exception:
                pass
        return self._default_icon()

    def _default_icon(self) -> Image.Image:
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse([8, 8, 56, 56], fill="#0b3f8f", outline="#3abdf0", width=3)
        draw.text((20, 20), "PDC", fill="white", font_size=20)
        return img

    def _on_show(self, icon: pystray.Icon, item: pystray.MenuItem):
        icon.stop()
        self.show_callback()

    def _on_hide(self, icon: pystray.Icon, item: pystray.MenuItem):
        self.hide_callback()

    def _on_launch(self, icon: pystray.Icon, item: pystray.MenuItem):
        self.launch_callback()

    def _on_quit(self, icon: pystray.Icon, item: pystray.MenuItem):
        icon.stop()
        self.quit_callback()

    def run(self):
        menu = pystray.Menu(
            pystray.MenuItem("Mostrar", self._on_show, default=True),
            pystray.MenuItem("Abrir soporte remoto", self._on_launch),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Salir", self._on_quit),
        )
        self.icon = pystray.Icon(APP_NAME, self._create_image(), APP_NAME, menu)
        self.icon.run()

    def start(self):
        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self.run, daemon=True)
            self._thread.start()
            LOGGER.info("System tray iniciado")

    def stop(self):
        if self.icon:
            self.icon.stop()
            LOGGER.info("System tray detenido")


def create_tray(
    show_callback: Callable[[], None],
    hide_callback: Callable[[], None],
    launch_callback: Callable[[], None],
    quit_callback: Callable[[], None],
) -> SystemTray:
    return SystemTray(show_callback, hide_callback, launch_callback, quit_callback)