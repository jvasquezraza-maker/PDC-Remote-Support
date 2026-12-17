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
    server = RemoteSupportServer(host=host, port=port)
    try:
        asyncio.run(server.start())
        # Mantener corriendo
        import signal
        loop = asyncio.get_event_loop()
        stop = asyncio.Event()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, stop.set)
        loop.run_until_complete(stop.wait())
    except KeyboardInterrupt:
        pass
    finally:
        asyncio.run(server.stop())
        print("Servidor detenido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
