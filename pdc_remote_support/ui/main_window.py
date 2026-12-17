"""Ventana principal de PDC Remote Support (cliente colaborador + consola IT)."""

from __future__ import annotations

import asyncio
import threading
from typing import Optional

import customtkinter as ctk

from pdc_remote_support.audit.auditor import AuditLogger
from pdc_remote_support.config import get_config, set_config, APP_NAME, APP_VERSION, AUTHOR
from pdc_remote_support.engine.input import RemoteInputController
from pdc_remote_support.engine.session import SessionManager, SessionStatus
from pdc_remote_support.indicator import SessionIndicator
from pdc_remote_support.network.client import RemoteSupportClient
from pdc_remote_support.network.protocol import (
    MessageType,
    ProtocolMessage,
    make_input_event,
    make_session_request,
)
from pdc_remote_support.ui.session_viewer import SessionViewer
from pdc_remote_support.ui.styles import THEMES


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1100x700")
        ctk.set_appearance_mode(get_config("theme", "dark"))

        self.machine_id = None
        self._client: Optional[RemoteSupportClient] = None
        self._session_manager = SessionManager()
        self._input_controller = RemoteInputController()
        self._indicator = SessionIndicator()
        self._audit = AuditLogger(enabled=get_config("audit_enabled", True))
        self._viewers: dict[str, SessionViewer] = {}
        self._peers: dict[str, str] = {}
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._thread: Optional[threading.Thread] = None
        self._theme = get_config("theme", "dark")

        self._build_ui()
        self._init_network()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(sidebar, text="PDC", font=ctk.CTkFont(size=32, weight="bold")).pack(pady=(30, 8))
        ctk.CTkLabel(sidebar, text="REMOTE SUPPORT", font=ctk.CTkFont(size=14, weight="bold")).pack()
        ctk.CTkLabel(sidebar, text="Soporte remoto propio", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(4, 20))

        self.btn_conn = ctk.CTkButton(sidebar, text="Conectar al servidor", command=self._toggle_connection)
        self.btn_conn.pack(pady=6, padx=20, fill="x")

        ctk.CTkLabel(sidebar, text="Equipos disponibles", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=(20, 6), padx=20, anchor="w")
        self.list_peers = ctk.CTkScrollableFrame(sidebar, height=260)
        self.list_peers.pack(padx=20, pady=6, fill="both", expand=True)

        self.btn_req = ctk.CTkButton(sidebar, text="Solicitar sesión", command=self._request_selected, state="disabled")
        self.btn_req.pack(pady=6, padx=20, fill="x")

        self.btn_theme = ctk.CTkButton(sidebar, text="Cambiar tema", command=self._toggle_theme, width=120)
        self.btn_theme.pack(pady=(20, 6), padx=20)

        ctk.CTkLabel(sidebar, text=f"ID: {self.machine_id or '…'[:8]}…", font=ctk.CTkFont(size=10), text_color="gray").pack(side="bottom", pady=(0, 12))

        main = ctk.CTkTabview(self)
        main.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        tab_sessions = main.add("Sesiones")
        tab_audit = main.add("Auditoría")
        tab_admin = main.add("Consola IT")

        self._build_sessions_tab(tab_sessions)
        self._build_audit_tab(tab_audit)
        self._build_admin_tab(tab_admin)

        self.status_label = ctk.CTkLabel(self, text="Desconectado", text_color="#94a3b8")
        self.status_label.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=(0, 4))

    def _build_sessions_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        self.active_list = ctk.CTkScrollableFrame(parent, label_text="Sesiones activas")
        self.active_list.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

    def _build_audit_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        self.audit_text = ctk.CTkTextbox(parent, state="disabled")
        self.audit_text.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

    def _build_admin_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(parent, text="Consola de administración IT", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=20)
        ctk.CTkLabel(parent, text="Gestionar equipos y sesiones de la organización", text_color="gray").pack()

    def _init_network(self):
        self._thread = threading.Thread(target=self._run_event_loop, daemon=True)
        self._thread.start()

    def _run_event_loop(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._client = RemoteSupportClient(
            host=get_config("server_host", "127.0.0.1"),
            port=get_config("server_port", 8443),
        )
        self._client.set_callbacks(
            on_message=self._on_network_message,
            on_connect=self._on_connected,
            on_disconnect=self._on_disconnected,
        )
        fut = asyncio.run_coroutine_threadsafe(self._client.connect(), self._loop)
        self._loop.run_forever()

    def _on_connected(self):
        self.after(0, lambda: self.status_label.configure(text="Conectado", text_color="#22c55e"))
        self.after(0, lambda: self.btn_conn.configure(text="Desconectar"))

    def _on_disconnected(self):
        self.after(0, lambda: self.status_label.configure(text="Desconectado", text_color="#ef4444"))
        self.after(0, lambda: self.btn_conn.configure(text="Conectar al servidor"))

    def _toggle_connection(self):
        if self._client and self._client._connected:
            self._disconnect()
        else:
            self._connect()

    def _connect(self):
        if not self._client:
            return
        asyncio.run_coroutine_threadsafe(self._client.connect(), self._loop)

    def _disconnect(self):
        if not self._client:
            return
        asyncio.run_coroutine_threadsafe(self._client.disconnect(), self._loop)

    def _on_network_message(self, msg: ProtocolMessage):
        self.after(0, lambda: self._handle_message_ui(msg))

    def _handle_message_ui(self, msg: ProtocolMessage):
        if msg.type == MessageType.HELLO_ACK:
            self.machine_id = msg.payload.get("machine_id", "")
            server_key = msg.payload.get("server_public_key", "")
            token = f"auth:{self.machine_id}"
            if self._client:
                asyncio.run_coroutine_threadsafe(self._client.authenticate(token), self._loop)

        elif msg.type == MessageType.AUTH_RESPONSE:
            ok = msg.payload.get("success", False)
            self.after(0, lambda: self.status_label.configure(
                text="Autenticado" if ok else "Auth fallido",
                text_color="#22c55e" if ok else "#ef4444"
            ))

        elif msg.type == MessageType.SESSION_REQUEST:
            sid = msg.session_id or msg.payload.get("session_id", "")
            requester = msg.payload.get("requester_id", "desconocido")
            self._show_session_dialog(sid, requester)

        elif msg.type == MessageType.SESSION_ACCEPT:
            sid = msg.session_id or msg.payload.get("session_id", "")
            self._start_viewer(sid)

        elif msg.type == MessageType.SESSION_REJECT:
            sid = msg.session_id or msg.payload.get("session_id", "")
            reason = msg.payload.get("reason", "Rechazado")
            self.after(0, lambda: self.status_label.configure(text=f"Rechazado: {reason}", text_color="#ef4444"))

        elif msg.type == MessageType.ERROR:
            self.after(0, lambda: self.status_label.configure(text=msg.payload.get("error", "Error"), text_color="#ef4444"))

    def _show_session_dialog(self, session_id: str, requester: str):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Solicitud de sesión remota")
        dlg.geometry("400x180")
        dlg.transient(self)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text=f"{requester} solicita control remoto", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20, 8))
        ctk.CTkLabel(dlg, text="¿Aceptas la conexión?").pack(pady=4)

        btns = ctk.CTkFrame(dlg, fg_color="transparent")
        btns.pack(pady=16)

        def accept():
            self._accept_session(session_id)
            dlg.destroy()

        def reject():
            self._reject_session(session_id)
            dlg.destroy()

        ctk.CTkButton(btns, text="Aceptar", command=accept, fg_color="#22c55e", hover_color="#16a34a").pack(side="left", padx=8)
        ctk.CTkButton(btns, text="Rechazar", command=reject, fg_color="#ef4444", hover_color="#dc2626").pack(side="left", padx=8)

    def _accept_session(self, session_id: str):
        self._session_manager.start_session(session_id)
        self._indicator.show()
        self._input_controller.enable()
        self._add_active_session(session_id)
        self.after(0, lambda: self.status_label.configure(text="Sesión aceptada", text_color="#22c55e"))

    def _reject_session(self, session_id: str):
        if self._client:
            asyncio.run_coroutine_threadsafe(
                self._client.send_input_event(session_id, "session_reject", {"reason": "Usuario rechazó"}), self._loop
            )

    def _start_viewer(self, session_id: str):
        self._session_manager.start_session(session_id)
        self._indicator.show()
        self._input_controller.enable()
        viewer = SessionViewer(self, session_id, on_input=self._send_input_event, on_end=lambda: self._end_session(session_id))
        self._viewers[session_id] = viewer
        self._add_active_session(session_id)

    def _send_input_event(self, event_type: str, data: dict):
        session = self._session_manager.active_session
        if not session or not self._client:
            return
        asyncio.run_coroutine_threadsafe(
            self._client.send_input_event(session.session_id, event_type, data), self._loop
        )

    def _end_session(self, session_id: str):
        self._session_manager.end_session(session_id)
        self._indicator.hide()
        self._input_controller.disable()
        viewer = self._viewers.pop(session_id, None)
        if viewer:
            try:
                viewer.destroy()
            except Exception:
                pass
        self._refresh_active_list()

    def _add_active_session(self, session_id: str):
        self._refresh_active_list()

    def _refresh_active_list(self):
        for widget in self.active_list.winfo_children():
            widget.destroy()
        for sid in self._viewers:
            ctk.CTkLabel(self.active_list, text=f"Sesión {sid[:8]}", text_color="#22c55e").pack(anchor="w", padx=8, pady=4)

    def _toggle_theme(self):
        new_theme = "light" if self._theme == "dark" else "dark"
        self._theme = new_theme
        ctk.set_appearance_mode(new_theme)
        set_config("theme", new_theme)

    def destroy(self):
        self._indicator.hide()
        if self._client:
            try:
                asyncio.run_coroutine_threadsafe(self._client.disconnect(), self._loop)
            except Exception:
                pass
        if self._loop:
            self._loop.call_soon_threadsafe(self._loop.stop)
        super().destroy()


def run_app():
    app = MainWindow()
    app.mainloop()
