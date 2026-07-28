# Contributing to Avexia AirTouch AI Pro

Thank you for your interest in contributing to **Avexia AirTouch AI Pro**! We welcome pull requests, bug reports, feature suggestions, and documentation improvements from developers of all skill levels.

---

## 🛠️ Development Setup

1. **Fork & Clone**:
   ```bash
   git clone https://github.com/AvexiaSolutions/Avexia-AirTouch-AI.git
   cd Avexia-AirTouch-AI
   ```

2. **Create a Virtual Environment**:
   - **Windows**: `install_windows.bat` or `python -m venv venv && venv\Scripts\activate`
   - **macOS/Linux**: `python3 -m venv venv && source venv/bin/activate`

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application**:
   ```bash
   python app.py
   ```

---

## 🏗️ Core Architecture Overview

- **`app.py`**: The main PyQt5 commercial application entry point. Orchestrates the 3D Splash Screen, Control Panel GUI, and Background Daemon.
- **`core/service.py`**: A `QThread` daemon that captures video frames (Webcam or DroidCam Wi-Fi stream), runs MediaPipe hand landmarking, and executes OS commands headlessly.
- **`core/gesture_engine.py`**: Contains scale-invariant pinch gesture detection (Left Click, Right Click, Drag & Drop, and Two-Finger Vertical Scrolling).
- **`core/mouse_smoother.py`**: Implements Exponential Moving Average (EMA) and deadzone anti-jitter algorithms.
- **`ui/control_panel.py`**: 4-Tab Glassmorphic PyQt5 Control Panel with System Tray support.

---

## 🤝 Guidelines for Pull Requests

- Ensure code syntax compiles cleanly (`python -m py_compile app.py core/*.py ui/*.py`).
- Keep UI components responsive and test on at least one OS platform (Windows, macOS, or Linux).
- Document any new config keys in `core/config_manager.py` `DEFAULT_CONFIG`.
