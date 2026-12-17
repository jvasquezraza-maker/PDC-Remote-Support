"""Punto de entrada de PDC Remote Support (motor propio v2)."""

from __future__ import annotations

import sys

from pdc_remote_support.ui.main_window import run_app


def main() -> int:
    run_app()
    return 0


if __name__ == "__main__":
    sys.exit(main())
