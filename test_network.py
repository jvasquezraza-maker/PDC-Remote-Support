"""Prueba rápida de conectividad cliente-servidor (red local)."""

import asyncio
import sys
import threading
import time

from pdc_remote_support.network.server import RemoteSupportServer
from pdc_remote_support.network.client import RemoteSupportClient
from pdc_remote_support.network.protocol import ProtocolMessage, MessageType


async def run_test():
    server = RemoteSupportServer(host="127.0.0.1", port=18443)
    await server.start()

    client = RemoteSupportClient(host="127.0.0.1", port=18443)
    messages = []

    def on_message(msg):
        messages.append(msg)
        print(f"[CLIENT] Recibido: type={msg.type.name} payload={msg.payload}")

    def on_connect():
        print("[CLIENT] Conectado")

    def on_disconnect():
        print("[CLIENT] Desconectado")

    client.set_callbacks(on_message=on_message, on_connect=on_connect, on_disconnect=on_disconnect)

    ok = await client.connect()
    assert ok, "Cliente no pudo conectar"
    await asyncio.sleep(0.5)

    # Esperar HELLO_ACK
    await asyncio.sleep(0.5)
    hello_acks = [m for m in messages if m.type == MessageType.HELLO_ACK]
    assert len(hello_acks) > 0, "No se recibió HELLO_ACK"
    print(f"[TEST] HELLO_ACK recibido, server_key presente: {bool(hello_acks[0].payload.get('server_public_key'))}")

    # Autenticar (simulado)
    client._authenticated = True

    # Solicitar sesión a sí mismo (test de enrutamiento)
    await client.request_session(client.machine_id)
    await asyncio.sleep(0.5)

    session_reqs = [m for m in messages if m.type == MessageType.SESSION_REQUEST]
    print(f"[TEST] Mensajes de sesión recibidos: {len(session_reqs)}")

    await client.disconnect()
    await server.stop()
    print("[TEST] Prueba superada")


if __name__ == "__main__":
    asyncio.run(run_test())
