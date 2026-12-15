import sys
import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config import APP_NAME, APP_VERSION, YEAR, AUTHOR, get_config_path, set_config_path, THEMES
from logger import LOGGER
from rustdesk_launcher import find_rustdesk, get_rustdesk_version, is_rustdesk_running, launch_rustdesk, set_rustdesk_path
from tray import create_tray
from autostart import is_auto_start_enabled, set_auto_start
from updater import check_update_now


class PDCRemoteSupport(tk.Tk):
    def __init__(self, auto_launch: bool = False, minimized: bool = False):
        super().__init__()
        self.title(f"{APP_NAME} - {YEAR}")
        self.geometry("980x620")
        self.minsize(900, 560)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.logo_image = None
        self._auto_launch = auto_launch
        self._minimized = minimized
        self._tray = None
        self._theme = get_config_path("theme")
        self._apply_theme()
        self._build_ui()
        self._refresh_status()
        self._setup_tray()
        if auto_launch:
            self.after(500, self._auto_launch_rustdesk)
        if minimized:
            self.withdraw()

    def _apply_theme(self):
        theme = THEMES.get(self._theme, THEMES["dark"])
        self.configure(bg=theme["bg_main"])
        self._current_theme = theme

    def _toggle_theme(self):
        self._theme = "light" if self._theme == "dark" else "dark"
        set_config_path("theme", self._theme)
        self._apply_theme()
        self._rebuild_ui()

    def _rebuild_ui(self):
        for widget in self.winfo_children():
            widget.destroy()
        self._build_ui()
        self._refresh_status()

    def _build_ui(self):
        theme = self._current_theme

        sidebar = tk.Frame(self, bg=theme["bg_sidebar"], width=265)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        content = tk.Frame(self, bg=theme["bg_content"])
        content.pack(side="right", fill="both", expand=True)

        self._build_sidebar(sidebar, theme)
        self._build_content(content, theme)

    def _build_sidebar(self, parent: tk.Frame, theme: dict):
        base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        logo_path = base_dir / "assets" / "pdc_logo.png"

        if logo_path.exists():
            try:
                img = tk.PhotoImage(file=str(logo_path))
                max_w = 220
                factor = max(1, img.width() // max_w)
                self.logo_image = img.subsample(factor, factor)
                tk.Label(parent, image=self.logo_image, bg=theme["bg_sidebar"]).pack(pady=(30, 12))
            except tk.TclError:
                tk.Label(parent, text="PDC", fg=theme["fg_accent"], bg=theme["bg_sidebar"], font=("Segoe UI", 38, "bold")).pack(pady=(45, 15))

        tk.Label(parent, text="PDC REMOTE SUPPORT", fg=theme["fg_primary"], bg=theme["bg_sidebar"], font=("Segoe UI", 16, "bold")).pack()
        tk.Label(parent, text="Soporte remoto seguro, rápido y confiable", fg=theme["fg_secondary"], bg=theme["bg_sidebar"], wraplength=220, font=("Segoe UI", 10)).pack(pady=(8, 30))

        buttons = [
            ("Conexión", self.launch_remote),
            ("Transferencia de archivos", self.launch_remote),
            ("Chat", self.launch_remote),
            ("Configuración", self.show_settings),
            ("Acerca de", self.show_about),
        ]
        for text, command in buttons:
            btn = tk.Button(
                parent, text=text, command=command, anchor="w", padx=24,
                fg=theme["fg_primary"], bg=theme["btn_bg"], activebackground=theme["btn_hover"],
                activeforeground=theme["fg_primary"], bd=0, font=("Segoe UI", 11), cursor="hand2"
            )
            btn.pack(fill="x", padx=15, pady=5, ipady=10)

        theme_btn = tk.Button(
            parent, text=f"Tema: {'Claro' if self._theme == 'light' else 'Oscuro'}", command=self._toggle_theme,
            anchor="w", padx=24, fg=theme["fg_primary"], bg=theme["btn_bg"], activebackground=theme["btn_hover"],
            activeforeground=theme["fg_primary"], bd=0, font=("Segoe UI", 10), cursor="hand2"
        )
        theme_btn.pack(fill="x", padx=15, pady=5, ipady=8)

        tk.Label(parent, text=f"Versión {APP_VERSION}", fg=theme["fg_muted"], bg=theme["bg_sidebar"], font=("Segoe UI", 9)).pack(side="bottom", pady=(0, 12))
        tk.Label(parent, text=f"Creado por {AUTHOR}", fg=theme["fg_accent"], bg=theme["bg_sidebar"], font=("Segoe UI", 9, "bold")).pack(side="bottom", pady=(0, 5))

    def _build_content(self, parent: tk.Frame, theme: dict):
        header = tk.Frame(parent, bg=theme["bg_content"])
        header.pack(fill="x", padx=40, pady=(38, 8))
        tk.Label(header, text="Este equipo", fg=theme["fg_accent"], bg=theme["bg_content"], font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Accede al soporte remoto de PDC mediante una conexión autorizada.", fg=theme["fg_secondary"], bg=theme["bg_content"], font=("Segoe UI", 11)).pack(anchor="w", pady=(8, 0))

        card = tk.Frame(parent, bg=theme["bg_card"], highlightthickness=1, highlightbackground=theme["fg_border"])
        card.pack(fill="x", padx=40, pady=25)

        tk.Label(card, text="Motor de conexión", fg=theme["fg_muted"], bg=theme["bg_card"], font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", padx=25, pady=(22, 5))
        self.status_label = tk.Label(card, text="Buscando RustDesk...", fg=theme["fg_warning"], bg=theme["bg_card"], font=("Segoe UI", 15, "bold"))
        self.status_label.grid(row=1, column=0, sticky="w", padx=25, pady=(0, 22))

        self.launch_btn = tk.Button(
            card, text="Abrir soporte remoto", command=self.launch_remote,
            fg="white", bg=theme["btn_primary"], activebackground=theme["btn_primary_hover"], activeforeground="white",
            bd=0, font=("Segoe UI", 12, "bold"), cursor="hand2", padx=22, pady=12
        )
        self.launch_btn.grid(row=0, column=1, rowspan=2, padx=25, pady=20)
        card.columnconfigure(0, weight=1)

        features = tk.Frame(parent, bg=theme["bg_content"])
        features.pack(fill="both", expand=True, padx=40, pady=(5, 20))
        feature_data = [
            ("PANTALLA", "Control remoto con autorización visible"),
            ("ARCHIVOS", "Envío y recepción de archivos"),
            ("CHAT", "Comunicación durante la sesión"),
            ("SEGURIDAD", "Conexión cifrada mediante el motor remoto"),
        ]
        for i, (title, desc) in enumerate(feature_data):
            box = tk.Frame(features, bg=theme["bg_card"], highlightthickness=1, highlightbackground=theme["fg_border"])
            box.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
            tk.Label(box, text=title, fg=theme["fg_accent"], bg=theme["bg_card"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(16, 6))
            tk.Label(box, text=desc, fg=theme["fg_primary"], bg=theme["bg_card"], wraplength=250, justify="left", font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(0, 18))
        for col in range(2):
            features.columnconfigure(col, weight=1)
        for row in range(2):
            features.rowconfigure(row, weight=1)

        footer = tk.Label(parent, text=f"© {YEAR} PDC Solutions  •  Creado por {AUTHOR}", fg=theme["fg_muted"], bg=theme["bg_content"], font=("Segoe UI", 9))
        footer.pack(pady=(0, 18))

    def _setup_tray(self):
        if get_config_path("minimize_to_tray"):
            self._tray = create_tray(
                show_callback=self._show_window,
                hide_callback=self._hide_window,
                launch_callback=self.launch_remote,
                quit_callback=self._quit_app,
            )
            self._tray.start()

    def _show_window(self):
        self.after(0, lambda: (self.deiconify(), self.lift(), self.focus_force()))

    def _hide_window(self):
        self.after(0, self.withdraw)

    def _quit_app(self):
        self.after(0, self._on_close)

    def _on_close(self):
        if get_config_path("close_to_tray") and self._tray:
            self.withdraw()
            LOGGER.info("Minimizado a bandeja del sistema")
        else:
            LOGGER.info("Aplicación cerrada por el usuario")
            if self._tray:
                self._tray.stop()
            self.destroy()

    def _refresh_status(self):
        theme = self._current_theme
        rustdesk = find_rustdesk()
        if rustdesk:
            version = get_rustdesk_version(rustdesk)
            version_str = f" v{version}" if version else ""
            self.status_label.configure(text=f"Listo para conectar{version_str}", fg=theme["fg_success"])
            self.launch_btn.configure(state="normal", bg=theme["btn_primary"])
        else:
            self.status_label.configure(text="RustDesk no encontrado", fg=theme["fg_warning"])
            self.launch_btn.configure(state="normal", bg=theme["btn_primary"])

    def _auto_launch_rustdesk(self):
        if is_rustdesk_running():
            self.status_label.configure(text="RustDesk ya en ejecución", fg=self._current_theme["fg_success"])
            LOGGER.info("RustDesk ya está en ejecución, no se lanza automáticamente")
            return
        success, msg = launch_rustdesk()
        if success:
            self.status_label.configure(text="Soporte remoto abierto", fg=self._current_theme["fg_success"])
        else:
            self.status_label.configure(text="Error al abrir RustDesk", fg=self._current_theme["fg_error"])
        LOGGER.info(f"Auto-launch: {msg}")

    def launch_remote(self):
        rustdesk = find_rustdesk()
        if not rustdesk:
            answer = messagebox.askyesno(
                "Motor remoto no encontrado",
                "Para realizar conexiones, coloca rustdesk.exe junto a PDC Remote Support o selecciona su ubicación.\n\n¿Deseas localizarlo ahora?",
            )
            if not answer:
                return
            selected = filedialog.askopenfilename(title="Seleccionar rustdesk.exe", filetypes=[("RustDesk", "rustdesk.exe"), ("Ejecutables", "*.exe")])
            if not selected:
                return
            if not set_rustdesk_path(Path(selected)):
                messagebox.showerror("Error", "El archivo seleccionado no es un rustdesk.exe válido")
                return
            rustdesk = Path(selected)

        if is_rustdesk_running():
            if not messagebox.askyesno("Ya en ejecución", "RustDesk ya está corriendo. ¿Deseas abrir otra instancia?"):
                return

        try:
            subprocess.Popen([str(rustdesk)], cwd=str(rustdesk.parent), creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            self.status_label.configure(text="Soporte remoto abierto", fg=self._current_theme["fg_success"])
            LOGGER.info(f"RustDesk lanzado desde UI: {rustdesk}")
        except OSError as exc:
            messagebox.showerror("No se pudo abrir", f"No fue posible iniciar el motor remoto.\n\n{exc}")
            LOGGER.error(f"Error lanzando RustDesk: {exc}")

    def show_settings(self):
        SettingsWindow(self)

    def show_about(self):
        messagebox.showinfo(
            f"Acerca de {APP_NAME}",
            f"{APP_NAME}\nVersión {APP_VERSION}\n\n"
            "Interfaz corporativa para acceso a soporte remoto.\n"
            "Motor de conexión: RustDesk.\n\n"
            f"© {YEAR} PDC Solutions\nCreado por {AUTHOR}",
        )


class SettingsWindow(tk.Toplevel):
    def __init__(self, parent: PDCRemoteSupport):
        super().__init__(parent)
        self.parent = parent
        self.title("Configuración")
        self.geometry("520x480")
        self.resizable(False, False)
        self.configure(bg=parent._current_theme["bg_content"])
        self.transient(parent)
        self.grab_set()

        theme = parent._current_theme

        tk.Label(self, text="Configuración", fg=theme["fg_accent"], bg=theme["bg_content"], font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)

        general_frame = tk.Frame(notebook, bg=theme["bg_content"])
        notebook.add(general_frame, text="General")

        self._build_general_tab(general_frame, theme)

        rustdesk_frame = tk.Frame(notebook, bg=theme["bg_content"])
        notebook.add(rustdesk_frame, text="RustDesk")

        self._build_rustdesk_tab(rustdesk_frame, theme)

        tk.Button(self, text="Cerrar", command=self.destroy, fg="white", bg=theme["btn_primary"], activebackground=theme["btn_primary_hover"], bd=0, font=("Segoe UI", 10), padx=20, pady=8).pack(pady=15)

    def _build_general_tab(self, parent: tk.Frame, theme: dict):
        tk.Label(parent, text="Comportamiento de la ventana", fg=theme["fg_primary"], bg=theme["bg_content"], font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(15, 10))

        minimize_var = tk.BooleanVar(value=get_config_path("minimize_to_tray"))
        tk.Checkbutton(parent, text="Minimizar a bandeja del sistema", variable=minimize_var,
                       fg=theme["fg_primary"], bg=theme["bg_content"], selectcolor=theme["bg_card"],
                       activebackground=theme["bg_content"], font=("Segoe UI", 10),
                       command=lambda: set_config_path("minimize_to_tray", minimize_var.get())).pack(anchor="w", padx=20, pady=5)

        close_var = tk.BooleanVar(value=get_config_path("close_to_tray"))
        tk.Checkbutton(parent, text="Cerrar ventana minimiza a bandeja (no sale)", variable=close_var,
                       fg=theme["fg_primary"], bg=theme["bg_content"], selectcolor=theme["bg_card"],
                       activebackground=theme["bg_content"], font=("Segoe UI", 10),
                       command=lambda: set_config_path("close_to_tray", close_var.get())).pack(anchor="w", padx=20, pady=5)

        auto_start_var = tk.BooleanVar(value=is_auto_start_enabled())
        tk.Checkbutton(parent, text="Iniciar automáticamente con Windows", variable=auto_start_var,
                       fg=theme["fg_primary"], bg=theme["bg_content"], selectcolor=theme["bg_card"],
                       activebackground=theme["bg_content"], font=("Segoe UI", 10),
                       command=lambda: self._toggle_auto_start(auto_start_var.get())).pack(anchor="w", padx=20, pady=5)

        tk.Label(parent, text="Tema", fg=theme["fg_primary"], bg=theme["bg_content"], font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(20, 10))

        theme_var = tk.StringVar(value=self.parent._theme)
        tk.Radiobutton(parent, text="Oscuro", variable=theme_var, value="dark",
                       fg=theme["fg_primary"], bg=theme["bg_content"], selectcolor=theme["bg_card"],
                       activebackground=theme["bg_content"], font=("Segoe UI", 10),
                       command=lambda: self._change_theme(theme_var.get())).pack(anchor="w", padx=20, pady=5)
        tk.Radiobutton(parent, text="Claro", variable=theme_var, value="light",
                       fg=theme["fg_primary"], bg=theme["bg_content"], selectcolor=theme["bg_card"],
                       activebackground=theme["bg_content"], font=("Segoe UI", 10),
                       command=lambda: self._change_theme(theme_var.get())).pack(anchor="w", padx=20, pady=5)

    def _build_rustdesk_tab(self, parent: tk.Frame, theme: dict):
        rustdesk = find_rustdesk()
        version = get_rustdesk_version(rustdesk) if rustdesk else None

        tk.Label(parent, text="Motor de conexión detectado", fg=theme["fg_primary"], bg=theme["bg_content"], font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(15, 10))

        if rustdesk:
            tk.Label(parent, text=f"Ruta: {rustdesk}", fg=theme["fg_secondary"], bg=theme["bg_content"], font=("Segoe UI", 10), wraplength=460).pack(anchor="w", padx=20, pady=5)
            if version:
                tk.Label(parent, text=f"Versión: {version}", fg=theme["fg_secondary"], bg=theme["bg_content"], font=("Segoe UI", 10)).pack(anchor="w", padx=20, pady=5)
        else:
            tk.Label(parent, text="No se encontró RustDesk", fg=theme["fg_error"], bg=theme["bg_content"], font=("Segoe UI", 10)).pack(anchor="w", padx=20, pady=5)

        tk.Button(parent, text="Cambiar ubicación de RustDesk", command=self._change_rustdesk_path,
                  fg="white", bg=theme["btn_primary"], activebackground=theme["btn_primary_hover"], bd=0, font=("Segoe UI", 10), padx=15, pady=8).pack(anchor="w", padx=20, pady=20)

        tk.Label(parent, text="Servidores", fg=theme["fg_primary"], bg=theme["bg_content"], font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(15, 10))
        tk.Label(parent, text="PDC Remote Support utiliza los servidores públicos configurados por RustDesk.\nLas conexiones deben ser autorizadas por el usuario remoto.",
                 fg=theme["fg_secondary"], bg=theme["bg_content"], font=("Segoe UI", 10), wraplength=460, justify="left").pack(anchor="w", padx=20, pady=5)

        tk.Label(parent, text="Actualizaciones", fg=theme["fg_primary"], bg=theme["bg_content"], font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(15, 10))
        tk.Button(parent, text="Buscar actualizaciones", command=lambda: check_update_now(self),
                  fg="white", bg=theme["btn_primary"], activebackground=theme["btn_primary_hover"], bd=0, font=("Segoe UI", 10), padx=15, pady=8).pack(anchor="w", padx=20, pady=5)

    def _toggle_auto_start(self, enabled: bool):
        if set_auto_start(enabled):
            LOGGER.info(f"Auto-inicio {'activado' if enabled else 'desactivado'}")
        else:
            messagebox.showerror("Error", "No se pudo cambiar la configuración de auto-inicio")

    def _change_theme(self, theme: str):
        if theme != self.parent._theme:
            self.parent._theme = theme
            set_config_path("theme", theme)
            self.parent._apply_theme()
            self.parent._rebuild_ui()
            self.destroy()

    def _change_rustdesk_path(self):
        selected = filedialog.askopenfilename(title="Seleccionar rustdesk.exe", filetypes=[("RustDesk", "rustdesk.exe"), ("Ejecutables", "*.exe")])
        if selected and set_rustdesk_path(Path(selected)):
            self.destroy()
            messagebox.showinfo("Éxito", "Ruta de RustDesk actualizada correctamente")
        elif selected:
            messagebox.showerror("Error", "El archivo seleccionado no es un rustdesk.exe válido")


def run_app(auto_launch: bool = False, minimized: bool = False) -> None:
    app = PDCRemoteSupport(auto_launch=auto_launch, minimized=minimized)
    app.mainloop()