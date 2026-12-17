"""Visor de pantalla remota y control de sesión."""

from __future__ import annotations

import base64
import io
import threading
from typing import Callable, Optional

import customtkinter as ctk
from PIL import Image, ImageTk


class SessionViewer(ctk.CTkToplevel):
    def __init__(self, master, session_id: str, on_input=None, on_end=None):
        super().__init__(master)
        self.session_id = session_id
        self._on_input = on_input
        self._on_end = on_end
        self._title = f"Sesión remota - {session_id[:8]}"
        self.title(self._title)
        self.geometry("1024x768")
        self._current_image: Optional[ImageTk.PhotoImage] = None
        self._running = True

        self._build_ui()
        self._bind_input()

        # Cerrar al cerrar ventana
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.canvas = ctk.CTkCanvas(self, bg="#0f172a", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 4))

        self.btn_end = ctk.CTkButton(
            toolbar, text="Finalizar sesión", fg_color="#ef4444",
            hover_color="#dc2626", command=self._on_close
        )
        self.btn_end.pack(side="right", padx=6)

        self.status = ctk.CTkLabel(toolbar, text="Esperando pantalla...", text_color="#94a3b8")
        self.status.pack(side="left", padx=6)

    def _bind_input(self):
        self.canvas.bind("<KeyPress>", self._on_key_press)
        self.canvas.bind("<KeyRelease>", self._on_key_release)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Button-1>", lambda e: self._on_mouse_click(e, "left", True))
        self.canvas.bind("<ButtonRelease-1>", lambda e: self._on_mouse_click(e, "left", False))
        self.canvas.bind("<Button-3>", lambda e: self._on_mouse_click(e, "right", True))
        self.canvas.bind("<ButtonRelease-3>", lambda e: self._on_mouse_click(e, "right", False))
        self.canvas.bind("<MouseWheel>", self._on_mouse_scroll)
        self.canvas.focus_set()

    def update_frame(self, frame_bytes: bytes, width: int, height: int):
        try:
            img = Image.open(io.BytesIO(frame_bytes))
            img = img.resize((self.canvas.winfo_width() or 1024, self.canvas.winfo_height() or 768))
            self._current_image = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self._current_image)
            self.status.configure(text="Pantalla remota activa", text_color="#22c55e")
        except Exception as exc:
            self.status.configure(text=f"Error de frame: {exc}", text_color="#ef4444")

    def _on_key_press(self, event):
        if self._on_input:
            self._on_input("key_press", {"key": event.keysym})

    def _on_key_release(self, event):
        if self._on_input:
            self._on_input("key_release", {"key": event.keysym})

    def _on_mouse_move(self, event):
        if self._on_input:
            self._on_input("mouse_move", {"x": event.x, "y": event.y})

    def _on_mouse_click(self, event, button: str, pressed: bool):
        if self._on_input:
            self._on_input("mouse_click", {"button": button, "pressed": pressed, "x": event.x, "y": event.y})

    def _on_mouse_scroll(self, event):
        if self._on_input:
            self._on_input("mouse_scroll", {"dx": 0, "dy": int(event.delta / 120)})

    def _on_close(self):
        self._running = False
        if self._on_end:
            self._on_end()
        self.destroy()
