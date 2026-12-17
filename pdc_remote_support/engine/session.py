"""Gestión de sesiones remotas de PDC Remote Support."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional


class SessionStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    ENDED = "ended"
    REJECTED = "rejected"


@dataclass
class RemoteSession:
    session_id: str
    requester_id: str
    target_id: str
    status: SessionStatus = SessionStatus.PENDING
    started_at: Optional[float] = None
    ended_at: Optional[float] = None
    duration_seconds: float = 0.0


class SessionManager:
    def __init__(self):
        self._sessions: dict[str, RemoteSession] = {}
        self._active_session: Optional[RemoteSession] = None
        self._on_session_start: Optional[Callable[[RemoteSession], None]] = None
        self._on_session_end: Optional[Callable[[RemoteSession], None]] = None

    def create_session(self, session_id: str, requester_id: str, target_id: str) -> RemoteSession:
        session = RemoteSession(session_id=session_id, requester_id=requester_id, target_id=target_id)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[RemoteSession]:
        return self._sessions.get(session_id)

    def start_session(self, session_id: str) -> bool:
        session = self._sessions.get(session_id)
        if not session or session.status != SessionStatus.PENDING:
            return False
        session.status = SessionStatus.ACTIVE
        session.started_at = time.time()
        self._active_session = session
        if self._on_session_start:
            self._on_session_start(session)
        return True

    def end_session(self, session_id: str) -> bool:
        session = self._sessions.get(session_id)
        if not session or session.status != SessionStatus.ACTIVE:
            return False
        session.status = SessionStatus.ENDED
        session.ended_at = time.time()
        if session.started_at:
            session.duration_seconds = session.ended_at - session.started_at
        if self._active_session and self._active_session.session_id == session_id:
            self._active_session = None
        if self._on_session_end:
            self._on_session_end(session)
        return True

    @property
    def active_session(self) -> Optional[RemoteSession]:
        return self._active_session

    def set_callbacks(self, on_session_start=None, on_session_end=None) -> None:
        self._on_session_start = on_session_start
        self._on_session_end = on_session_end
