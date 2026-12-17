@echo off
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" main.py
echo.
echo [Mo-Inktrace] program exited, error code: %errorlevel%
pause