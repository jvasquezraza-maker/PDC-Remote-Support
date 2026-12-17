"""Control remoto de teclado y ratón para el motor remoto de PDC."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Optional

from pynput.keyboard import Controller as KeyboardController, Key, KeyCode
from pynput.mouse import Controller as MouseController, Button


@dataclass
class InputEvent:
    event_type: str  # key_press, key_release, mouse_move, mouse_click, mouse_scroll
    data: dict


class RemoteInputController:
    def __init__(self):
        self._keyboard = KeyboardController()
        self._mouse = MouseController()
        self._enabled = False

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    @property
    def enabled(self) -> bool:
        return self._enabled

    def handle_event(self, event: InputEvent) -> bool:
        if not self._enabled:
            return False
        try:
            if event.event_type == "key_press":
                self._press_key(event.data.get("key", ""))
            elif event.event_type == "key_release":
                self._release_key(event.data.get("key", ""))
            elif event.event_type == "mouse_move":
                x = event.data.get("x", 0)
                y = event.data.get("y", 0)
                self._mouse.position = (x, y)
            elif event.event_type == "mouse_click":
                btn = event.data.get("button", "left")
                pressed = event.data.get("pressed", True)
                self._mouse_button(btn, pressed)
            elif event.event_type == "mouse_scroll":
                dx = event.data.get("dx", 0)
                dy = event.data.get("dy", 0)
                self._mouse.scroll(dx, dy)
            return True
        except Exception as exc:
            print(f"[INPUT] Error procesando evento: {exc}")
            return False

    def _press_key(self, key_str: str) -> None:
        key = self._parse_key(key_str)
        self._keyboard.press(key)

    def _release_key(self, key_str: str) -> None:
        key = self._parse_key(key_str)
        self._keyboard.release(key)

    def _parse_key(self, key_str: str):
        if not key_str:
            return KeyCode.from_char("")
        special = {
            "enter": Key.enter, "esc": Key.esc, "tab": Key.tab, "space": Key.space,
            "shift": Key.shift, "ctrl": Key.ctrl, "alt": Key.alt, "cmd": Key.cmd,
            "backspace": Key.backspace, "delete": Key.delete, "up": Key.up,
            "down": Key.down, "left": Key.left, "right": Key.right,
        }
        if key_str in special:
            return special[key_str]
        return KeyCode.from_char(key_str)

    def _mouse_button(self, button: str, pressed: bool) -> None:
        btn_map = {"left": Button.left, "right": Button.right, "middle": Button.middle}
        btn = btn_map.get(button, Button.left)
        if pressed:
            self._mouse.press(btn)
        else:
            self._mouse.release(btn)
