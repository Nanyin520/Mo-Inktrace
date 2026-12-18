@echo off
cd /d "%~dp0"

if exist "run_local_debug.bat" (
  call "run_local_debug.bat"
  echo.
  echo [Mo-Inktrace] program exited, error code: %errorlevel%
  pause
  exit /b
)

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" -c "import PySide6, numpy, PIL, cryptography, reportlab" >nul 2>nul
if errorlevel 1 (
  echo [Mo-Inktrace] Python dependencies are missing.
  echo Install Python 3.10+ and run: pip install -r requirements.txt
  echo Or run the packaged app: dist\Mo-Inktrace\Mo-Inktrace.exe
  pause
  exit /b 1
)

"%PY%" main.py
echo.
echo [Mo-Inktrace] program exited, error code: %errorlevel%
pause