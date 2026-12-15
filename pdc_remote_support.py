import sys

from cli import parse_args, print_version, print_help
from logger import LOGGER
from ui import run_app


def main() -> int:
    args = parse_args(sys.argv[1:])

    if args.help:
        print_help()
        return 0

    if args.version:
        print_version()
        return 0

    LOGGER.info(f"Iniciando PDC Remote Support v1.0.0")
    if args.auto_launch:
        LOGGER.info("Modo auto-launch activado")
    if args.minimized:
        LOGGER.info("Modo minimizado activado")

    run_app(auto_launch=args.auto_launch, minimized=args.minimized)
    return 0


if __name__ == "__main__":
    sys.exit(main())