"""Registro de conexiones y auditoría de PDC Remote Support."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from pdc_remote_support.config import CONFIG_DIR


class AuditLogger:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._db_path = CONFIG_DIR / "audit.db"
        self._conn: Optional[sqlite3.Connection] = None
        if self.enabled:
            self._init_db()

    def _init_db(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                requester_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                status TEXT NOT NULL,
                started_at TEXT,
                ended_at TEXT,
                duration_seconds REAL,
                machine_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                event_type TEXT NOT NULL,
                detail TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def log_connection(self, session_id: str, requester_id: str, target_id: str,
                       status: str, machine_id: str, started_at: str = None,
                       ended_at: str = None, duration: float = None) -> None:
        if not self.enabled or not self._conn:
            return
        self._conn.execute(
            "INSERT INTO connections (session_id, requester_id, target_id, status, started_at, ended_at, duration_seconds, machine_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (session_id, requester_id, target_id, status, started_at, ended_at, duration, machine_id, datetime.utcnow().isoformat()),
        )
        self._conn.commit()

    def log_event(self, session_id: str, event_type: str, detail: str = "") -> None:
        if not self.enabled or not self._conn:
            return
        self._conn.execute(
            "INSERT INTO events (session_id, event_type, detail, created_at) VALUES (?, ?, ?, ?)",
            (session_id, event_type, detail, datetime.utcnow().isoformat()),
        )
        self._conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None
