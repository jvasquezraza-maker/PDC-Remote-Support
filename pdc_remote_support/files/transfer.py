"""Transferencia de archivos autorizada para PDC Remote Support."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Optional


class FileTransfer:
    def __init__(self, on_chunk: Optional[Callable[[int, int], None]] = None):
        self._on_chunk = on_chunk
        self._enabled = True

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    @property
    def enabled(self) -> bool:
        return self._enabled

    def send_file(self, file_path: str, on_progress: Optional[Callable[[int, int], None]] = None) -> bytes:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
        data = path.read_bytes()
        total = len(data)
        chunk_size = 65536
        offset = 0
        while offset < total:
            chunk = data[offset:offset + chunk_size]
            if on_progress:
                on_progress(offset, total)
            offset += chunk_size
        if on_progress:
            on_progress(total, total)
        return data

    def receive_file(self, data: bytes, destination: str) -> str:
        dest = Path(destination)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return str(dest)
