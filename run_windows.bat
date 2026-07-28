@echo off
title Avexia AirTouch AI Pro
color 0B

if not exist "venv" (
    echo [WARN] Virtual environment not found. Running installer...
    call install_windows.bat
    exit /b
)

call venv\Scripts\activate
echo [SYSTEM] Launching Avexia AirTouch AI Pro...
python app.py
