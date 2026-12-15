@echo off
setlocal
cd /d "%~dp0"
echo =============================================
echo PDC Remote Support 2026 - Compilacion Windows
echo =============================================
where py >nul 2>nul
if errorlevel 1 (
  echo No se encontro Python. Instale Python 3.11, 3.12 o 3.13 y marque Add Python to PATH.
  pause
  exit /b 1
)
if exist .venv rmdir /s /q .venv
py -m venv .venv
if errorlevel 1 goto :error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo Compilando con PyInstaller...

set PYI_ARGS=--noconfirm --clean --windowed --name "PDC Remote Support" --add-data "assets;assets" --hidden-import=pystray --hidden-import=PIL --hidden-import=psutil --hidden-import=win32api --hidden-import=winreg

if exist version_info.txt (
  set PYI_ARGS=%PYI_ARGS% --version-file version_info.txt
)

if exist assets\pdc_logo.ico (
  set PYI_ARGS=%PYI_ARGS% --icon assets\pdc_logo.ico
) else if exist assets\pdc_logo.png (
  echo Nota: Se recomienda convertir pdc_logo.png a .ico para el icono del ejecutable
)

pyinstaller %PYI_ARGS% pdc_remote_support.py
if errorlevel 1 goto :error

echo.
echo Compilacion terminada.
echo Ejecutable: dist\PDC Remote Support\PDC Remote Support.exe
echo Copie rustdesk.exe dentro de esa misma carpeta para habilitar la conexion remota.
pause
exit /b 0

:error
echo.
echo Ocurrio un error durante la compilacion.
pause
exit /b 1