@echo off
setlocal

cd /d "%~dp0..\backend"

powershell -NoProfile -ExecutionPolicy Bypass -Command "if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) { exit 0 } exit 1" >nul 2>nul
if not errorlevel 1 (
  echo Backend is already running: http://127.0.0.1:8000
  pause
  exit /b 0
)

if not exist ".venv\Scripts\python.exe" (
  echo Python virtual environment not found. Creating it now...
  python -m venv .venv
  if errorlevel 1 (
    echo Failed to create Python virtual environment.
    pause
    exit /b 1
  )
)

".venv\Scripts\python.exe" -c "import fastapi, pydantic_settings, sqlalchemy, langchain_openai" >nul 2>nul
if errorlevel 1 (
  echo Installing or repairing backend dependencies. This may take a few minutes...
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Backend dependency installation failed.
    pause
    exit /b 1
  )
)

if not exist ".env" (
  echo backend\.env was not found.
  echo Please create backend\.env and configure DASHSCOPE_API_KEY first.
  pause
  exit /b 1
)

echo.
echo Starting backend: http://127.0.0.1:8000
".venv\Scripts\python.exe" run.py
