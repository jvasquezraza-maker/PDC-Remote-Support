"""Indicador visible durante sesiones remotas de PDC Remote Support."""

from __future__ import annotations

import tkinter as tk


class SessionIndicator:
    """Ventana de borde que indica que una sesión remota está activa."""

    def __init__(self, master=None):
        self._window = None
        self._label = None
        self._active = False

    def show(self, message: str = "Sesión remota activa - PDC Remote Support") -> None:
        if self._active:
            return
        self._active = True
        self._window = tk.Toplevel()
        self._window.overrideredirect(True)
        self._window.attributes("-topmost", True)
        self._window.configure(bg="#d32f2f")
        self._window.geometry("400x60+100+100")

        self._label = tk.Label(
            self._window,
            text=message,
            fg="white",
            bg="#d32f2f",
            font=("Segoe UI", 11, "bold"),
            padx=12,
            pady=8,
        )
        self._label.pack(expand=True, fill="both")

        btn_close = tk.Button(
            self._window,
            text="Finalizar sesión",
            command=self.hide,
            bg="white",
            fg="#d32f2f",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        btn_close.pack(pady=(0, 6))

    def hide(self) -> None:
        self._active = False
        if self._window:
            try:
                self._window.destroy()
            except Exception:
                pass
            self._window = None
            self._label = None

    @property
    def active(self) -> bool:
        return self._active
