@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dobble Maker
if not exist ".venv\Scripts\python.exe" (
  echo Prvni spusteni: vytvarim prostredi a instaluji knihovny...
  python -m venv .venv || (echo Python nebyl nalezen. Nainstalujte Python 3.10+ z python.org & pause & exit /b 1)
  ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
)
echo Dobble Maker bezi na http://127.0.0.1:8765  (zavrenim tohoto okna aplikaci ukoncite)
".venv\Scripts\python.exe" -m app.server
pause
