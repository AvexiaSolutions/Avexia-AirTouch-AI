#!/usr/bin/env bash
set -e

# ==============================================================================
# Avexia AirTouch AI Pro - Linux Setup & Launcher
# ==============================================================================

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}=======================================================${NC}"
echo -e "${CYAN}        AVEXIA AIRTOUCH AI PRO - LINUX SETUP           ${NC}"
echo -e "${CYAN}=======================================================${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python 3 not found! Please install python3 and python3-venv.${NC}"
    exit 1
fi

VENV_DIR="venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${CYAN}[SYSTEM] Creating Python Virtual Environment...${NC}"
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

MODEL_FILE="hand_landmarker.task"
if [ ! -f "$MODEL_FILE" ]; then
    echo -e "${CYAN}[SYSTEM] Downloading Hand Landmarker AI Model...${NC}"
    curl -L -o "$MODEL_FILE" "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
fi

echo -e "${GREEN}[SYSTEM] Launching Avexia AirTouch AI Pro...${NC}"
python3 app.py
