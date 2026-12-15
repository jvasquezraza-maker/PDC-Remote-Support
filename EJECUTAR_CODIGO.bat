@echo off
cd /d "%~dp0"

if "%~1"=="" (
  py pdc_remote_support.py
) else (
  py pdc_remote_support.py %*
)

pause