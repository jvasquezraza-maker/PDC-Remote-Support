@echo off
setlocal
cd /d "%~dp0"
echo =============================================
echo PDC Remote Support 2026 - Build Completo
echo =============================================

echo.
echo [1/3] Compilando aplicacion con PyInstaller...
call INSTALAR_Y_COMPILAR.bat
if errorlevel 1 (
  echo Error en compilacion PyInstaller
  pause
  exit /b 1
)

echo.
echo [2/3] Verificando Inno Setup...
where iscc >nul 2>nul
if errorlevel 1 (
  echo Inno Setup no encontrado. Instale Inno Setup 6+ desde https://jrsoftware.org/isinfo.php
  echo Saltando creacion de instalador...
  goto :skip_installer
)

echo.
echo [3/3] Creando instalador con Inno Setup...
iscc setup.iss
if errorlevel 1 (
  echo Error creando instalador
  pause
  exit /b 1
)

echo.
echo =============================================
echo Build completado exitosamente!
echo Ejecutable: dist\PDC Remote Support\PDC Remote Support.exe
echo Instalador: installer\PDC_Remote_Support_Setup_1.0.0.exe
echo =============================================
pause
exit /b 0

:skip_installer
echo.
echo Build parcial completado (solo ejecutable portable).
echo Ejecutable: dist\PDC Remote Support\PDC Remote Support.exe
pause
exit /b 0