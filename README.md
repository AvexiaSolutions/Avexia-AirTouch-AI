# 🌌 Avexia AirTouch AI - Pro Level Commercial Edition

<div align="center">

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-00FFFF?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![AI Engine](https://img.shields.io/badge/AI%20Engine-MediaPipe%20%7C%20OpenCV-FF6600?style=for-the-badge)
![GUI](https://img.shields.io/badge/GUI-PyQt5%20Glassmorphism-00CC77?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)
[![GitHub Repo](https://img.shields.io/badge/GitHub-AvexiaSolutions%2FAvexia--AirTouch--AI-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/AvexiaSolutions/Avexia-AirTouch-AI)

**Next-Generation Neural Hand Tracking & Touchless Desktop Mouse Controller**  
*Control your Windows, Mac, or Linux desktop seamlessly with hand gestures and phone cameras via DroidCam—running silently in the background.*

</div>

---

## ✨ Why Avexia AirTouch AI Pro?

Unlike traditional camera demos that require an open video popup window, **Avexia AirTouch AI Pro** is a **commercial-grade desktop background daemon**. It runs silently in your System Tray / Menu Bar, welcomes you with a futuristic 3D neural particle splash animation, and gives you total control over cursor speed, click delays, and camera sources through a 4-Tab Glassmorphism Control Panel.

### 🌟 Key Features

- **🎯 Headless Background Daemon**: Operates silently in the background (`QThread` daemon) with ultra-low CPU/RAM usage.
- **📱 Multi-Source Camera Selector**: Switch effortlessly between:
  - Built-in / USB Webcams (`Camera Index 0, 1, 2`)
  - **DroidCam Wi-Fi HTTP Streams** (`http://192.168.1.X:4747/video`) with automatic connection retry & failover!
- **👆 Pro AI Gestures**:
  - **Left Click**: Quick pinch between Thumb and Index tip.
  - **Right Click**: Quick pinch between Thumb and Middle tip.
  - **Drag & Drop**: Hold Thumb and Index tip pinch across screen.
  - **Two-Finger Vertical Scroll**: Extend Index & Middle fingers and move vertically to scroll web pages smoothly.
- **⚡ Precision Tuning**: Adjust aiming speed (`min_alpha`), max velocity, click delay before dragging (`0.10s - 0.50s`), pinch sensitivity, and anti-jitter deadzones.
- **🖥️ 4-Tab Glassmorphism Control Panel & System Tray**: Manage all settings visually without typing terminal commands.
- **🚀 Cross-Platform OS Autostart**: One-click toggle to run automatically when your Windows, Mac, or Linux PC boots.

---

## 🏗️ System Architecture

```
                                  +---------------------------------------+
                                  |     Avexia AirTouch AI Pro (app.py)   |
                                  +-------------------+-------------------+
                                                      |
                    +---------------------------------+---------------------------------+
                    |                                 |                                 |
         +----------v----------+          +-----------v-----------+         +-----------v-----------+
         |  3D Particle Splash |          |   4-Tab Control Panel |         | Headless AI Daemon    |
         |     (ui/splash.py)  |          | (ui/control_panel.py) |         |   (core/service.py)   |
         +---------------------+          +-----------+-----------+         +-----------+-----------+
                                                      |                                 |
                                             config_manager.py                 hand_tracker.py (MediaPipe)
                                             autostart.py (OS Boot)            mouse_smoother.py (EMA/ROI)
                                                                               gesture_engine.py (PyAutoGUI)
```

---

## 🚀 One-Click Installation & Quickstart

First, clone the repository from GitHub:
```bash
git clone https://github.com/AvexiaSolutions/Avexia-AirTouch-AI.git
cd Avexia-AirTouch-AI
```

We provide 1-Click install and launcher scripts for every major operating system so you don't need to type terminal commands!

### 🪟 Windows (10 / 11)
1. Double-click `install_windows.bat` to automatically create the virtual environment, install dependencies, and download the MediaPipe AI model.
2. To run anytime later, double-click `run_windows.bat`.

### 🍏 macOS (Apple Silicon M1/M2/M3/M4 & Intel Mac)
1. Open Terminal in the project directory and run:
   ```bash
   chmod +x install_mac.sh run_mac.sh
   ./install_mac.sh
   ```
2. **⚠️ Critical macOS Permissions Required**:
   - macOS will prompt for **Camera** and **Accessibility** access.
   - Go to `System Settings -> Privacy & Security -> Accessibility`, click `+`, and add **Terminal** (or **Python**).
   - Go to `System Settings -> Privacy & Security -> Camera`, and enable access.
3. To launch anytime later, run `./run_mac.sh`.

### 🐧 Linux (Ubuntu / Debian / Fedora / Arch)
1. In terminal, make scripts executable and install:
   ```bash
   chmod +x install_linux.sh run_linux.sh
   ./install_linux.sh
   ```
2. To launch anytime later, run `./run_linux.sh`.

---

## 📱 DroidCam Wi-Fi Setup Guide

Use your smartphone camera as a high-definition AI tracking sensor:
1. Install **DroidCam** on your Android/iOS phone and connect to the same Wi-Fi network as your PC.
2. Open DroidCam on your phone and note the **Browser IP / HTTP URL** (e.g., `http://192.168.1.100:4747`).
3. Open the **Avexia AirTouch AI Control Panel** -> Go to **Tab 1: 🎮 Camera & View**.
4. Select `"URL (DroidCam Wi-Fi Stream HTTP URL)"`, type your phone's stream URL (with `/video` at the end, e.g. `http://192.168.1.100:4747/video`), and click **"Connect / Reconnect Camera"**.

---

## 🎮 AI Gestures Reference

| Gesture Action | Hand Shape | Description |
| :--- | :--- | :--- |
| **Move Cursor** | Index Finger Tip (`#8`) | Aim with your index finger tip. Coordinates map smoothly to your screen using EMA filtering. |
| **Left Click** | Thumb (`#4`) + Index (`#8`) Pinch | Quick touch and release between thumb and index tips. |
| **Drag & Drop** | Hold Thumb (`#4`) + Index (`#8`) Pinch | Hold pinch for `>0.15s` (customizable) to grab items, move cursor, and release to drop. |
| **Right Click** | Thumb (`#4`) + Middle (`#12`) Pinch | Quick touch between thumb and middle finger tips. |
| **Two-Finger Scroll**| Index (`#8`) + Middle (`#12`) Extended | Hold index and middle fingers extended together and move up/down to scroll web pages. |

---

## 🛠️ Project Structure

```text
avexia-airtouch-ai/
├── app.py                     # Main application entry point (3D Splash + GUI + AI Daemon)
├── requirements.txt           # Python dependencies (OpenCV, MediaPipe, PyQt5, PyAutoGUI)
├── hand_landmarker.task       # Google MediaPipe 21-landmark neural model
├── ai_mouse_config.json       # Automatically generated user configuration
│
├── core/                      # AI & Backend Engine Modules
│   ├── service.py             # Headless QThread daemon & camera switching
│   ├── gesture_engine.py      # Gestures, click delay & two-finger vertical scroll
│   ├── mouse_smoother.py      # EMA smoothing & anti-jitter deadzone
│   ├── hand_tracker.py        # Hand tracking & distance estimation
│   ├── config_manager.py      # JSON config persistence
│   └── autostart.py           # Cross-platform startup persistence (Reg/LaunchAgent/XDG)
│
├── ui/                        # PyQt5 User Interface Modules
│   ├── splash.py              # 3D Dotted Neural Sphere Splash Screen
│   └── control_panel.py       # 4-Tab Glassmorphic GUI & System Tray Icon
│
├── install_windows.bat        # Windows 1-Click Setup
├── run_windows.bat            # Windows Launcher
├── install_mac.sh             # macOS Setup
├── run_mac.sh                 # macOS Launcher
├── install_linux.sh           # Linux Setup
└── run_linux.sh               # Linux Launcher
```

---

## 🤝 Contributing & License

Contributions, issues, and feature requests are welcome! See [`CONTRIBUTING.md`](file:///d:/Projects/AI%20Mouse/CONTRIBUTING.md) for guidelines.  
Distributed under the **MIT License**. See [`LICENSE`](file:///d:/Projects/AI%20Mouse/LICENSE) for details.

---

<div align="center">
  <b>Built with ❤️ by the Avexia AirTouch AI Project Team</b>
</div>
