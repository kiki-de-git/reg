@echo off
setlocal EnableExtensions

set "ROOT=%~dp0"

echo Starting Ecommerce RAG Knowledge Base...
echo.
echo Backend and frontend will open in two separate command windows.
echo Please keep those windows open while using the app.
echo.

start "RAG Backend" cmd /k ""%ROOT%scripts\start-backend.bat""
start "RAG Frontend" cmd /k ""%ROOT%scripts\start-frontend.bat""

echo Waiting for backend and frontend to become ready...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='SilentlyContinue'; function Wait-Url($url,$name,$maxSeconds){ Write-Host ('Waiting for '+$name+'...'); for($i=1; $i -le $maxSeconds; $i++){ try { $r=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2; if($r.StatusCode -ge 200 -and $r.StatusCode -lt 500){ Write-Host ($name+' is ready.'); return $true } } catch { }; Write-Host -NoNewline '.'; Start-Sleep -Seconds 1 }; Write-Host ''; Write-Host ($name+' did not become ready in '+$maxSeconds+' seconds.'); return $false }; if((Wait-Url 'http://127.0.0.1:8000/health' 'Backend' 90) -and (Wait-Url 'http://127.0.0.1:5173/login' 'Frontend' 90)){ exit 0 }; exit 1"

if errorlevel 1 (
  echo.
  echo Startup failed.
  echo Please check the two command windows named "RAG Backend" and "RAG Frontend".
  echo If one of them shows an error, send that screenshot to Codex.
  echo.
  pause
  exit /b 1
)

echo.
echo All services are ready.
start "" "http://127.0.0.1:5173/login"

echo.
echo App opened: http://127.0.0.1:5173/login
echo Admin account: admin / 123456
echo.
pause
exit /b 0
