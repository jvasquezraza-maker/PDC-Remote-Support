"""Punto de entrada del servidor de PDC Remote Support (red local)."""

from __future__ import annotations

import asyncio
import sys

from pdc_remote_support.config import APP_NAME, APP_VERSION, get_config
from pdc_remote_support.network.server import RemoteSupportServer


def main() -> int:
    host = get_config("server_host", "0.0.0.0")
    port = int(get_config("server_port", 8443))
    print(f"{APP_NAME} v{APP_VERSION} - Servidor de autenticación y conexiones")
    print(f"Escuchando en {host}:{port}")

    async def run_server():
        server = RemoteSupportServer(host=host, port=port)
        await server.start()
        stop = asyncio.Event()
        try:
            import signal
            loop = asyncio.get_event_loop()
            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    loop.add_signal_handler(sig, stop.set)
                except (NotImplementedError, OSError):
                    pass
        except Exception:
            pass
        await stop.wait()
        await server.stop()

    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        pass
    print("Servidor detenido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
