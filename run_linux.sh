#!/usr/bin/env bash
set -e

if [ ! -d "venv" ]; then
    echo "[WARN] Virtual environment not found. Running setup..."
    bash ./install_linux.sh
    exit 0
fi

source venv/bin/activate
echo "[SYSTEM] Starting Avexia AirTouch AI Pro..."
python3 app.py
