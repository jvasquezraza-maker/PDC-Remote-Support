"""Captura de pantalla para el motor remoto de PDC."""

from __future__ import annotations

from typing import Optional, Tuple

from mss import mss
from PIL import Image


class ScreenCapture:
    def __init__(self, monitor_index: int = 0):
        self._sct = mss()
        self._monitor_index = monitor_index
        self._monitors = self._sct.monitors

    @property
    def monitors(self) -> list:
        return self._monitors

    def get_monitor_rect(self, index: Optional[int] = None) -> dict:
        idx = index if index is not None else self._monitor_index
        if idx < 0 or idx >= len(self._monitors):
            idx = 0
        return self._monitors[idx]

    def capture(self, index: Optional[int] = None) -> Tuple[bytes, int, int]:
        monitor = self.get_monitor_rect(index)
        sct_img = self._sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)
        width, height = img.size
        return img.tobytes(), width, height

    def close(self) -> None:
        try:
            self._sct.close()
        except Exception:
            pass
