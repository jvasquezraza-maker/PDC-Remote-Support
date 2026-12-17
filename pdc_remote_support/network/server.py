"""Servidor de autenticación y conexiones de PDC Remote Support (prototipo red local)."""

from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass, field
from typing import Dict, Optional

from pdc_remote_support.crypto import generate_rsa_keypair, rsa_decrypt, serialize_public_key
from pdc_remote_support.identity import get_or_create_machine_id
from pdc_remote_support.network.protocol import (
    MessageType,
    ProtocolMessage,
    make_auth_response,
    make_error,
    make_hello_ack,
    make_peer_list_update,
    make_session_accept,
    make_session_reject,
)
from pdc_remote_support.ui.styles import THEMES  # noqa: F401  (reserva para futuro)


@dataclass
class PeerInfo:
    machine_id: str
    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter
    authenticated: bool = False
    public_key_pem: Optional[bytes] = None
    session_key: Optional[bytes] = None


class RemoteSupportServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8443):
        self.host = host
        self.port = port
        self._peers: Dict[str, PeerInfo] = {}
        self._sessions: Dict[str, Dict[str, str]] = {}
        self._private_key, self._public_key = generate_rsa_keypair()
        self._server = None
        self._running = False

    @property
    def public_key_pem(self) -> bytes:
        return serialize_public_key(self._public_key)

    async def start(self) -> None:
        self._server = await asyncio.start_server(self._handle_client, self.host, self.port)
        self._running = True
        print(f"[SERVER] Escuchando en {self.host}:{self.port}")

    async def stop(self) -> None:
        self._running = False
        if self._server:
            self._server.close()
            await self._server.wait_closed()

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        peer_id = str(uuid.uuid4())
        addr = writer.get_extra_info("peername")
        print(f"[SERVER] Conexión entrante de {addr} (peer {peer_id})")

        peer = PeerInfo(machine_id="", reader=reader, writer=writer)
        self._peers[peer_id] = peer

        try:
            while self._running:
                line = await reader.readline()
                if not line:
                    break
                try:
                    msg = ProtocolMessage.from_json(line.decode("utf-8").strip())
                except Exception as exc:
                    await self._send(peer, make_error(f"Mensaje inválido: {exc}"))
                    continue

                await self._route_message(peer_id, peer, msg)
        except (ConnectionResetError, asyncio.IncompleteReadError, OSError):
            pass
        finally:
            await self._disconnect_peer(peer_id)

    async def _send(self, peer: PeerInfo, msg: ProtocolMessage) -> None:
        try:
            writer = peer.writer
            data = (msg.to_json() + "\n").encode("utf-8")
            writer.write(data)
            await writer.drain()
        except (ConnectionResetError, OSError):
            pass

    async def _route_message(self, peer_id: str, peer: PeerInfo, msg: ProtocolMessage) -> None:
        if msg.type == MessageType.HELLO:
            machine_id = msg.payload.get("machine_id", "")
            peer.machine_id = machine_id
            self._peers[machine_id] = peer
            peers = self._get_authenticated_peers()
            await self._send(peer, make_hello_ack(machine_id, self.public_key_pem.decode("latin-1"), peers))
            await self._broadcast_peer_list()
            print(f"[SERVER] HELLO de {machine_id}")

        elif msg.type == MessageType.AUTH_REQUEST:
            await self._handle_auth(peer, msg)

        elif msg.type == MessageType.SESSION_REQUEST:
            await self._handle_session_request(peer_id, peer, msg)

        elif msg.type == MessageType.SESSION_ACCEPT:
            await self._handle_session_accept(peer, msg)

        elif msg.type == MessageType.SESSION_REJECT:
            await self._handle_session_reject(peer, msg)

        elif msg.type == MessageType.HEARTBEAT:
            await self._send(peer, ProtocolMessage(type=MessageType.HEARTBEAT_ACK))

        else:
            await self._send(peer, make_error(f"Tipo de mensaje no soportado: {msg.type}"))

    async def _handle_auth(self, peer: PeerInfo, msg: ProtocolMessage) -> None:
        token_encrypted = msg.payload.get("token", "")
        if not token_encrypted:
            await self._send(peer, make_auth_response(False, "Token faltante"))
            return
        try:
            token_bytes = rsa_decrypt(self._private_key, bytes.fromhex(token_encrypted))
            token = token_bytes.decode("utf-8")
            peer.authenticated = True
            await self._send(peer, make_auth_response(True, "Autenticado", peer.machine_id))
            await self._broadcast_peer_list()
            print(f"[SERVER] Autenticado {peer.machine_id}")
        except Exception as exc:
            await self._send(peer, make_auth_response(False, f"Auth fallido: {exc}"))

    async def _handle_session_request(self, peer_id: str, peer: PeerInfo, msg: ProtocolMessage) -> None:
        target_id = msg.payload.get("target_id", "")
        requester_id = msg.payload.get("requester_id", "")
        session_id = str(uuid.uuid4())

        if target_id not in self._peers:
            await self._send(peer, make_session_reject(session_id, "Destino no encontrado"))
            return

        target = self._peers[target_id]
        if not target.authenticated:
            await self._send(peer, make_session_reject(session_id, "Destino no autenticado"))
            return

        self._sessions[session_id] = {"requester": requester_id, "target": target_id, "status": "pending"}

        await self._send(
            target,
            ProtocolMessage(
                type=MessageType.SESSION_REQUEST,
                payload={"requester_id": requester_id, "session_id": session_id},
                session_id=session_id,
            ),
        )
        print(f"[SERVER] Solicitud de sesión {session_id}: {requester_id} -> {target_id}")

    async def _handle_session_accept(self, peer: PeerInfo, msg: ProtocolMessage) -> None:
        session_id = msg.session_id or msg.payload.get("session_id", "")
        if session_id in self._sessions:
            self._sessions[session_id]["status"] = "accepted"
            requester_id = self._sessions[session_id]["requester"]
            requester = self._peers.get(requester_id)
            if requester:
                await self._send(requester, make_session_accept(session_id))
                print(f"[SERVER] Sesión {session_id} aceptada")

    async def _handle_session_reject(self, peer: PeerInfo, msg: ProtocolMessage) -> None:
        session_id = msg.session_id or msg.payload.get("session_id", "")
        if session_id in self._sessions:
            self._sessions[session_id]["status"] = "rejected"
            requester_id = self._sessions[session_id]["requester"]
            requester = self._peers.get(requester_id)
            if requester:
                await self._send(requester, make_session_reject(session_id, msg.payload.get("reason", "Rechazado")))
                print(f"[SERVER] Sesión {session_id} rechazada")

    async def _disconnect_peer(self, peer_id: str) -> None:
        peer = self._peers.pop(peer_id, None)
        if peer and peer.machine_id:
            self._peers.pop(peer.machine_id, None)
            await self._broadcast_peer_list()
            try:
                peer.writer.close()
                await peer.writer.wait_closed()
            except Exception:
                pass

    def _get_authenticated_peers(self) -> list:
        seen = set()
        result = []
        for pid, p in self._peers.items():
            mid = p.machine_id
            if mid and p.authenticated and mid not in seen:
                seen.add(mid)
                result.append(mid)
        return result

    async def _broadcast_peer_list(self) -> None:
        peers = self._get_authenticated_peers()
        msg = make_peer_list_update(peers)
        for pid, peer in list(self._peers.items()):
            if peer.machine_id and peer.authenticated:
                await self._send(peer, msg)
