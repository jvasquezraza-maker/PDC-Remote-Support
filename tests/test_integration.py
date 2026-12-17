"""Prueba de integración: servidor + 2 clientes, conexión local con autorización explícita."""

import asyncio
import sys
import time

from pdc_remote_support.network.server import RemoteSupportServer
from pdc_remote_support.network.client import RemoteSupportClient
from pdc_remote_support.network.protocol import (
    MessageType,
    ProtocolMessage,
)


class TestClient:
    def __init__(self, host, port, name):
        self.host = host
        self.port = port
        self.name = name
        self.client = RemoteSupportClient(host=host, port=port)
        self.messages = []
        self.connected = False
        self.authenticated = False
        self.session_requests = []
        self.session_accepts = []
        self.session_rejects = []
        self.peers = []

    def set_callbacks(self):
        self.client.set_callbacks(
            on_message=self._on_message,
            on_connect=self._on_connect,
            on_disconnect=self._on_disconnect,
        )

    def _on_message(self, msg):
        self.messages.append(msg)
        if msg.type == MessageType.HELLO_ACK:
            self.client.machine_id = msg.payload.get("machine_id", "")
            self.peers = msg.payload.get("peers", [])
        elif msg.type == MessageType.PEER_LIST_UPDATE:
            self.peers = msg.payload.get("peers", [])
        elif msg.type == MessageType.AUTH_RESPONSE:
            self.authenticated = msg.payload.get("success", False)
        elif msg.type == MessageType.SESSION_REQUEST:
            self.session_requests.append(msg)
        elif msg.type == MessageType.SESSION_ACCEPT:
            self.session_accepts.append(msg)
        elif msg.type == MessageType.SESSION_REJECT:
            self.session_rejects.append(msg)

    def _on_connect(self):
        self.connected = True

    def _on_disconnect(self):
        self.connected = False

    async def connect(self):
        self.set_callbacks()
        return await self.client.connect()

    async def connect(self):
        self.set_callbacks()
        return await self.client.connect()

    async def authenticate(self):
        if self.client._server_public_key:
            token = f"auth:{self.client.machine_id}"
            await self.client.authenticate(token)
        else:
            self.client._authenticated = True

    async def request_session(self, target_id):
        await self.client.request_session(target_id)

    async def accept_session(self, session_id):
        await self.client.accept_session(session_id)

    async def reject_session(self, session_id):
        await self.client.reject_session(session_id, reason="Prueba de rechazo")

    async def disconnect(self):
        await self.client.disconnect()


async def main():
    # Iniciar servidor
    server = RemoteSupportServer(host="127.0.0.1", port=18444)
    await server.start()
    await asyncio.sleep(0.3)

    # Conectar dos clientes
    c1 = TestClient("127.0.0.1", 18444, "Cliente 1")
    c2 = TestClient("127.0.0.1", 18444, "Cliente 2")

    # Asignar IDs diferentes ANTES de conectar (simulando equipos distintos)
    c1.client.machine_id = "client-machine-id-alfa-12345"
    c2.client.machine_id = "client-machine-id-beta-67890"

    ok1 = await c1.connect()
    ok2 = await c2.connect()
    assert ok1 and ok2, "Clientes no pudieron conectar"
    await asyncio.sleep(0.5)

    # Autenticar
    await c1.authenticate()
    await c2.authenticate()
    await asyncio.sleep(0.5)

    print(f"[TEST] C1 ID: {c1.client.machine_id[:8]}... autenticado: {c1.authenticated}")
    print(f"[TEST] C2 ID: {c2.client.machine_id[:8]}... autenticado: {c2.authenticated}")
    print(f"[TEST] C1 peers: {c1.peers}")
    print(f"[TEST] C2 peers: {c2.peers}")

    # Verificar que se ven mutuamente
    assert c1.client.machine_id in c2.peers, "C2 no ve a C1"
    assert c2.client.machine_id in c1.peers, "C1 no ve a C2"
    print("[TEST] Clientes se ven mutuamente en la lista de peers")

    # Prueba 1: C1 solicita sesión a C2, C2 acepta
    target_c2 = c2.client.machine_id
    await c1.request_session(target_c2)
    await asyncio.sleep(0.5)

    assert len(c2.session_requests) == 1, "C2 no recibió solicitud de sesión"
    print("[TEST] C2 recibió solicitud de sesión de C1")

    # C2 acepta
    sid = c2.session_requests[0].session_id
    await c2.accept_session(sid)
    await asyncio.sleep(0.5)

    assert len(c1.session_accepts) == 1, "C1 no recibió aceptación de sesión"
    print("[TEST] C1 recibió aceptación de sesión -> conexión autorizada establecida")

    # Prueba 2: C1 solicita sesión a C2, C2 rechaza
    await c1.request_session(target_c2)
    await asyncio.sleep(0.5)

    assert len(c2.session_requests) == 2, "C2 no recibió segunda solicitud"
    sid2 = c2.session_requests[1].session_id
    await c2.reject_session(sid2)
    await asyncio.sleep(0.5)

    assert len(c1.session_rejects) == 1, "C1 no recibió rechazo de sesión"
    print("[TEST] C1 recibió rechazo de sesión de C2")

    # Limpieza
    await c1.disconnect()
    await c2.disconnect()
    await server.stop()

    print("\n[TODAS LAS PRUEBAS DE INTEGRACIÓN SUPERADAS]")


if __name__ == "__main__":
    asyncio.run(main())
