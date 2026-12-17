"""Generación y gestión del ID único por computadora."""

from __future__ import annotations

import hashlib
import platform
import uuid

from pdc_remote_support.config import get_config, set_config


def _gather_machine_fingerprint() -> str:
    parts = [
        platform.node(),
        platform.system(),
        platform.release(),
        platform.machine(),
        str(uuid.getnode()),
    ]
    return "|".join(parts)


def generate_machine_id() -> str:
    fingerprint = _gather_machine_fingerprint()
    return hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()


def get_or_create_machine_id() -> str:
    existing = get_config("machine_id", "")
    if existing:
        return existing
    machine_id = generate_machine_id()
    set_config("machine_id", machine_id)
    return machine_id
