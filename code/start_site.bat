@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Football league: setup ===
".venv\Scripts\python.exe" -m scripts.setup_site
if errorlevel 1 (
    echo.
    echo OSHIBKA pri setup_site. Skopiruj tekst vyshe i otprav Claude.
    pause
    exit /b 1
)
echo.
echo === Zapusk sayta: http://127.0.0.1:5000 ===
start "" http://127.0.0.1:5000
".venv\Scripts\python.exe" -m flask --app app run --debug
pause
