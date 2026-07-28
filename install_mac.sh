#!/usr/bin/env bash
set -e

# ==============================================================================
# Avexia AirTouch AI - macOS One-Click Installer & Launcher
# Works on Apple Silicon (M1/M2/M3/M4) & Intel Macs
# ==============================================================================

# Colors for pretty printing
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${CYAN}=======================================================${NC}"
echo -e "${CYAN}          AVEXIA AIRTOUCH AI - MAC SETUP               ${NC}"
echo -e "${CYAN}=======================================================${NC}"

# 1. Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python 3 was not found on your Mac!${NC}"
    echo -e "${YELLOW}Please install Python 3 by running: xcode-select --install${NC}"
    echo -e "${YELLOW}Or install via Homebrew: brew install python${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}[SYSTEM] Found ${PYTHON_VERSION}${NC}"

# 2. Setup Virtual Environment (venv)
VENV_DIR="venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${CYAN}[SYSTEM] Creating Python Virtual Environment ($VENV_DIR)...${NC}"
    python3 -m venv "$VENV_DIR"
else
    echo -e "${GREEN}[SYSTEM] Virtual Environment ($VENV_DIR) already exists.${NC}"
fi

# 3. Activate Virtual Environment & Upgrade pip
echo -e "${CYAN}[SYSTEM] Activating Virtual Environment and installing dependencies...${NC}"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip setuptools wheel

# 4. Install libraries from requirements.txt
pip install -r requirements.txt

# 5. Download AI Model if not present
MODEL_FILE="hand_landmarker.task"
if [ ! -f "$MODEL_FILE" ]; then
    echo -e "${CYAN}[SYSTEM] Downloading Hand Landmarker AI Model...${NC}"
    curl -L -o "$MODEL_FILE" "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    echo -e "${GREEN}[SYSTEM] AI Model downloaded successfully.${NC}"
else
    echo -e "${GREEN}[SYSTEM] AI Model ($MODEL_FILE) already downloaded.${NC}"
fi

# 6. Display Critical macOS Permission Instructions
echo -e "${YELLOW}=======================================================${NC}"
echo -e "${YELLOW}   [IMPORTANT] macOS Privacy & Security Permissions!   ${NC}"
echo -e "${YELLOW}=======================================================${NC}"
echo -e "${GREEN}To control the mouse cursor and webcam on macOS:${NC}"
echo -e "  1. Open ${CYAN}System Settings -> Privacy & Security -> Accessibility${NC}"
echo -e "     -> Grant permission to ${YELLOW}Terminal${NC} (or iTerm / VS Code)"
echo -e "  2. Open ${CYAN}System Settings -> Privacy & Security -> Camera${NC}"
echo -e "     -> Grant permission to ${YELLOW}Terminal${NC} (or iTerm / VS Code)"
echo -e "${YELLOW}=======================================================${NC}"
echo -e "${CYAN}[SYSTEM] Starting Avexia AirTouch AI...${NC}"
echo -e "Press ${YELLOW}'M'${NC} to pause/resume cursor, or ${YELLOW}'ESC'${NC} to exit."
echo -e "${YELLOW}=======================================================${NC}"

# 7. Run the Application
python3 app.py
