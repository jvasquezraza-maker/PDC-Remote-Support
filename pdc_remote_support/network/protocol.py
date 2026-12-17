"""Protocolo de mensajes de PDC Remote Support."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any, Dict, Optional


class MessageType(IntEnum):
    HELLO = 1
    HELLO_ACK = 2
    AUTH_REQUEST = 3
    AUTH_RESPONSE = 4
    SESSION_REQUEST = 5
    SESSION_RESPONSE = 6
    SESSION_ACCEPT = 7
    SESSION_REJECT = 8
    SCREEN_FRAME = 9
    INPUT_EVENT = 10
    HEARTBEAT = 11
    HEARTBEAT_ACK = 12
    FILE_TRANSFER_REQUEST = 13
    FILE_TRANSFER_RESPONSE = 14
    FILE_CHUNK = 15
    DISCONNECT = 16
    ERROR = 17
    PEER_LIST_UPDATE = 18


@dataclass
class ProtocolMessage:
    type: MessageType
    payload: Dict[str, Any] = field(default_factory=dict)
    session_id: Optional[str] = None
    message_id: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": int(self.type),
            "payload": self.payload,
            "session_id": self.session_id,
            "message_id": self.message_id,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), separators=(",", ":"))

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProtocolMessage":
        return cls(
            type=MessageType(data["type"]),
            payload=data.get("payload", {}),
            session_id=data.get("session_id"),
            message_id=data.get("message_id", ""),
        )

    @classmethod
    def from_json(cls, text: str) -> "ProtocolMessage":
        return cls.from_dict(json.loads(text))


def make_hello(machine_id: str, version: str) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.HELLO, payload={"machine_id": machine_id, "version": version})


def make_auth_request(machine_id: str, token: str) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.AUTH_REQUEST, payload={"machine_id": machine_id, "token": token})


def make_auth_response(success: bool, message: str, machine_id: str = "") -> ProtocolMessage:
    return ProtocolMessage(
        type=MessageType.AUTH_RESPONSE,
        payload={"success": success, "message": message, "machine_id": machine_id},
    )


def make_hello_ack(machine_id: str, server_public_key: str, peers: list = None) -> ProtocolMessage:
    return ProtocolMessage(
        type=MessageType.HELLO_ACK,
        payload={"machine_id": machine_id, "server_public_key": server_public_key, "peers": peers or []},
    )


def make_session_request(target_id: str, requester_id: str) -> ProtocolMessage:
    return ProtocolMessage(
        type=MessageType.SESSION_REQUEST,
        payload={"target_id": target_id, "requester_id": requester_id},
    )


def make_session_accept(session_id: str) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.SESSION_ACCEPT, payload={"accepted": True}, session_id=session_id)


def make_session_reject(session_id: str, reason: str) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.SESSION_REJECT, payload={"accepted": False, "reason": reason}, session_id=session_id)


def make_screen_frame(session_id: str, frame_data: bytes, width: int, height: int) -> ProtocolMessage:
    import base64
    return ProtocolMessage(
        type=MessageType.SCREEN_FRAME,
        payload={"frame": base64.b64encode(frame_data).decode("ascii"), "width": width, "height": height},
        session_id=session_id,
    )


def make_input_event(session_id: str, event_type: str, data: Dict[str, Any]) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.INPUT_EVENT, payload={"event": event_type, "data": data}, session_id=session_id)


def make_error(message: str) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.ERROR, payload={"error": message})


def make_peer_list_update(peers: list) -> ProtocolMessage:
    return ProtocolMessage(type=MessageType.PEER_LIST_UPDATE, payload={"peers": peers})
