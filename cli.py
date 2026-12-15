import argparse
import sys
from typing import NamedTuple, Optional, List


class CliArgs(NamedTuple):
    auto_launch: bool
    minimized: bool
    config_path: Optional[str]
    version: bool
    help: bool


def parse_args(args: Optional[List[str]] = None) -> CliArgs:
    parser = argparse.ArgumentParser(
        prog="PDC Remote Support",
        description="Interfaz corporativa para soporte remoto con RustDesk",
        add_help=False,
    )
    parser.add_argument("--auto-launch", action="store_true", help="Iniciar RustDesk automáticamente al abrir")
    parser.add_argument("--minimized", action="store_true", help="Iniciar minimizado en bandeja del sistema")
    parser.add_argument("--config", metavar="PATH", help="Ruta a archivo de configuración personalizado")
    parser.add_argument("--version", action="store_true", help="Mostrar versión y salir")
    parser.add_argument("-h", "--help", action="store_true", help="Mostrar esta ayuda y salir")

    parsed = parser.parse_args(args)
    return CliArgs(
        auto_launch=parsed.auto_launch,
        minimized=parsed.minimized,
        config_path=parsed.config,
        version=parsed.version,
        help=parsed.help,
    )


def print_version() -> None:
    from config import APP_NAME, APP_VERSION, AUTHOR, YEAR
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"© {YEAR} PDC Solutions - {AUTHOR}")


def print_help() -> None:
    print("Uso: PDC Remote Support [OPCIONES]")
    print()
    print("Opciones:")
    print("  --auto-launch    Iniciar RustDesk automáticamente al abrir")
    print("  --minimized      Iniciar minimizado en bandeja del sistema")
    print("  --config PATH    Usar archivo de configuración personalizado")
    print("  --version        Mostrar versión y salir")
    print("  -h, --help       Mostrar esta ayuda y salir")