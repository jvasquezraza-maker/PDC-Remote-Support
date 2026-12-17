"""Temas y estilos modernos de PDC Remote Support."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Theme:
    name: str
    bg_main: str
    bg_sidebar: str
    bg_content: str
    bg_card: str
    fg_primary: str
    fg_secondary: str
    fg_accent: str
    fg_muted: str
    fg_success: str
    fg_warning: str
    fg_error: str
    fg_border: str
    btn_bg: str
    btn_hover: str
    btn_primary: str
    btn_primary_hover: str


DARK_THEME = Theme(
    name="dark",
    bg_main="#0f172a",
    bg_sidebar="#1e293b",
    bg_content="#0f172a",
    bg_card="#334155",
    fg_primary="#f8fafc",
    fg_secondary="#94a3b8",
    fg_accent="#38bdf8",
    fg_muted="#64748b",
    fg_success="#22c55e",
    fg_warning="#eab308",
    fg_error="#ef4444",
    fg_border="#475569",
    btn_bg="#334155",
    btn_hover="#475569",
    btn_primary="#38bdf8",
    btn_primary_hover="#7dd3fc",
)

LIGHT_THEME = Theme(
    name="light",
    bg_main="#f8fafc",
    bg_sidebar="#f1f5f9",
    bg_content="#f8fafc",
    bg_card="#ffffff",
    fg_primary="#0f172a",
    fg_secondary="#475569",
    fg_accent="#0ea5e9",
    fg_muted="#64748b",
    fg_success="#16a34a",
    fg_warning="#ca8a04",
    fg_error="#dc2626",
    fg_border="#cbd5e1",
    btn_bg="#e2e8f0",
    btn_hover="#cbd5e1",
    btn_primary="#0ea5e9",
    btn_primary_hover="#38bdf8",
)

THEMES = {"dark": DARK_THEME, "light": LIGHT_THEME}
