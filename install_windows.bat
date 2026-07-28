@echo off
title Avexia AirTouch AI Pro - Windows Setup
color 0B

echo =======================================================
echo         AVEXIA AIRTOUCH AI PRO - WINDOWS SETUP
echo =======================================================

echo [SYSTEM] Creating Python Virtual Environment (venv)...
python -m venv venv

echo [SYSTEM] Activating Virtual Environment & updating pip...
call venv\Scripts\activate
pip install --upgrade pip setuptools wheel

echo [SYSTEM] Installing libraries from requirements.txt...
pip install -r requirements.txt

if not exist "hand_landmarker.task" (
    echo [SYSTEM] Downloading AI Hand Landmarker Model...
    curl -L -o hand_landmarker.task "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    echo [SYSTEM] Download Complete.
) else (
    echo [SYSTEM] AI Model already exists.
)

echo =======================================================
echo [SYSTEM] Starting Avexia AirTouch AI Pro...
echo =======================================================
python app.py
pause
