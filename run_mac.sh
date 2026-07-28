#!/usr/bin/env bash
set -e

# ==============================================================================
# Avexia AirTouch AI - macOS Quick Launcher
# ==============================================================================

if [ ! -d "venv" ]; then
    echo "[WARN] Virtual environment not found. Running full setup script..."
    bash ./install_mac.sh
    exit 0
fi

source venv/bin/activate
echo "[SYSTEM] Starting Avexia AirTouch AI Pro..."
python3 app.py
