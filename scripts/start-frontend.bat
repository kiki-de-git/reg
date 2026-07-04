@echo off
setlocal

cd /d "%~dp0..\frontend"

powershell -NoProfile -ExecutionPolicy Bypass -Command "if (Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue) { exit 0 } exit 1" >nul 2>nul
if not errorlevel 1 (
  echo Frontend is already running: http://127.0.0.1:5173
  pause
  exit /b 0
)

if not exist "node_modules" (
  echo Frontend dependencies not found. Installing now...
  npm install
  if errorlevel 1 (
    echo Frontend dependency installation failed.
    pause
    exit /b 1
  )
)

echo.
echo Starting frontend: http://127.0.0.1:5173
npm run dev
