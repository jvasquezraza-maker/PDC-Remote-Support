# PDC Remote Support v2.0.0-dev

Aplicación de escritorio remoto **propia e independiente**, desarrollada por PDC Solutions. No depende de RustDesk, AnyDesk, TeamViewer ni de ningún motor de terceros.

## Qué hace

PDC Remote Support es una solución completa de acceso remoto con motor propio de captura y transmisión de pantalla, control remoto de teclado y ratón con autorización del usuario, servidor de autenticación propio, cliente para colaboradores y consola de administración IT.

## Características principales

- **Motor propio**: Captura de pantalla y control remoto (teclado/mouse) desarrollados internamente.
- **ID único por computadora**: Identificador único generado a partir del hardware de la máquina.
- **Cliente y consola IT**: Interfaz para colaboradores y consola de administración para el departamento de IT.
- **Servidor propio**: Autenticación y establecimiento de conexiones mediante servidor interno.
- **Cifrado reconocido**: Comunicaciones cifradas con RSA-2048 (intercambio de claves) y AES-GCM / Fernet (cifrado de sesión) mediante la librería `cryptography`.
- **Transferencia de archivos autorizada**: Envío y recepción de archivos durante la sesión remota.
- **Windows 10 y 11**: Compatible con ambas versiones.
- **Inicio automático configurable**: Opción de iniciar con Windows.
- **Indicador visible**: Indicador en pantalla durante sesiones remotas activas.
- **Registro y auditoría**: Base de datos local SQLite con historial de conexiones y eventos.
- **Interfaz moderna**: UI con logo de PDC, temas claro/oscuro, desarrollado con CustomTkinter.
- **Instalador EXE y versión portable**: Distribución lista para instalar y ejecutar sin instalación.

## Arquitectura

```
pdc_remote_support/
├── config.py           # Configuración centralizada
├── identity.py         # ID único por máquina
├── crypto.py           # Cifrado (cryptography: RSA, AES-GCM, Fernet)
├── network/            # Capa de red (servidor, cliente, protocolo)
├── engine/             # Motor remoto (captura, input, sesiones)
├── files/              # Transferencia de archivos
├── audit/              # Registro de conexiones y auditoría
├── ui/                 # Interfaz de usuario (customtkinter)
├── autostart.py        # Inicio automático Windows
└── indicator.py        # Indicador de sesión visible
```

## Requisitos

- Windows 10 o Windows 11
- Python 3.11+ (para desarrollo)
- Dependencias: `cryptography`, `mss`, `Pillow`, `pynput`, `pywin32`, `customtkinter`

## Uso en red local (prototipo)

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Ejecutar el servidor
```bash
EJECUTAR_SERVIDOR.bat
```
O directamente:
```bash
python server_entry.py
```

### 3. Ejecutar el cliente
```bash
EJECUTAR_CLIENTE.bat
```
O directamente:
```bash
python main.py
```

### 4. Versión portable
```bash
PDC_Remote_Support_Portable.bat
```

## Compilación

### Ejecutable (PyInstaller)
```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --name "PDC Remote Support" main.py
```

### Servidor
```bash
pyinstaller --noconfirm --console --name "PDC Remote Support Server" server_entry.py
```

### Instalador EXE (Inno Setup)
Compilar `installer/setup.iss` con Inno Setup Compiler.

## Integración continua (GitHub Actions)

El workflow `.github/workflows/build.yml` compila automáticamente el ejecutable y el servidor en cada push a `main` o `develop/own-remote-engine`.

## Pruebas

```bash
python test_network.py
```

## Seguridad

- Todas las comunicaciones entre cliente y servidor usan TLS/cifrado simétrico por sesión.
- El intercambio inicial de claves usa RSA-2048 con OAEP.
- Las sesiones requieren autorización explícita del usuario remoto (indicador visible).
- Todas las conexiones se registran en auditoría local (SQLite).

## Licencia

Copyright © 2026 PDC Solutions. Creado por ING. Harry Vásquez.

## Versión anterior

La versión 1.0.0 (basada en RustDesk) se conserva como respaldo en la rama `backup/v1.0.0-original`.
