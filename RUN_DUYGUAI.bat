@echo off
title DuyguAI V3.0

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Once INSTALL.bat dosyasini calistirin.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" launcher.py

pause