"""Cliente de red de PDC Remote Support (prototipo red local)."""

from __future__ import annotations

import asyncio
from typing import Callable, Optional

from pdc_remote_support.crypto import generate_rsa_keypair, rsa_encrypt, deserialize_public_key
from pdc_remote_support.identity import get_or_create_machine_id
from pdc_remote_support.network.protocol import (
    MessageType,
    ProtocolMessage,
    make_auth_request,
    make_hello,
    make_input_event,
    make_session_accept,
    make_session_reject,
    make_session_request,
)


class RemoteSupportClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 8443):
        self.host = host
        self.port = port
        self.machine_id = get_or_create_machine_id()
        self._reader: Optional[asyncio.StreamReader] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._private_key, self._public_key = generate_rsa_keypair()
        self._server_public_key = None
        self._connected = False
        self._authenticated = False
        self._on_message: Optional[Callable[[ProtocolMessage], None]] = None
        self._on_connect: Optional[Callable[[], None]] = None
        self._on_disconnect: Optional[Callable[[], None]] = None

    def set_callbacks(self, on_message=None, on_connect=None, on_disconnect=None) -> None:
        self._on_message = on_message
        self._on_connect = on_connect
        self._on_disconnect = on_disconnect

    async def connect(self) -> bool:
        try:
            self._reader, self._writer = await asyncio.open_connection(self.host, self.port)
            self._connected = True
            await self._send(make_hello(self.machine_id, "2.0.0-dev"))
            asyncio.create_task(self._read_loop())
            if self._on_connect:
                self._on_connect()
            return True
        except (ConnectionRefusedError, OSError) as exc:
            print(f"[CLIENT] No se pudo conectar: {exc}")
            return False

    async def _read_loop(self) -> None:
        try:
            while self._connected:
                line = await self._reader.readline()
                if not line:
                    break
                try:
                    msg = ProtocolMessage.from_json(line.decode("utf-8").strip())
                    if msg.type == MessageType.HELLO_ACK:
                        self._server_public_key = msg.payload.get("server_public_key", "")
                    elif msg.type == MessageType.AUTH_RESPONSE:
                        self._authenticated = msg.payload.get("success", False)
                    if self._on_message:
                        self._on_message(msg)
                except Exception as exc:
                    print(f"[CLIENT] Error parseando mensaje: {exc}")
        except (ConnectionResetError, asyncio.IncompleteReadError, OSError):
            pass
        finally:
            self._connected = False
            if self._on_disconnect:
                self._on_disconnect()

    async def _send(self, msg: ProtocolMessage) -> None:
        if self._writer:
            self._writer.write((msg.to_json() + "\n").encode("utf-8"))
            await self._writer.drain()

    async def authenticate(self, token: str) -> None:
        public_key_obj = None
        if self._server_public_key:
            try:
                public_key_obj = deserialize_public_key(self._server_public_key.encode("utf-8"))
            except Exception:
                public_key_obj = None
        encrypted = rsa_encrypt(public_key_obj, token.encode("utf-8")) if public_key_obj else b""
        await self._send(make_auth_request(self.machine_id, encrypted.hex()))

    async def request_session(self, target_id: str) -> None:
        await self._send(make_session_request(target_id, self.machine_id))

    async def accept_session(self, session_id: str) -> None:
        await self._send(make_session_accept(session_id))

    async def reject_session(self, session_id: str, reason: str = "Usuario rechazó") -> None:
        await self._send(make_session_reject(session_id, reason))

    async def send_input_event(self, session_id: str, event_type: str, data: dict) -> None:
        await self._send(make_input_event(session_id, event_type, data))

    async def disconnect(self) -> None:
        self._connected = False
        if self._writer:
            try:
                self._writer.close()
                await self._writer.wait_closed()
            except Exception:
                pass
