import utils.clients
import utils.http_session
import utils.transport
import utils.session
import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# Ensure local project directory is in python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config_manager import ConfigManager
from core.autostart import AutoStartManager
from core.service import AIServiceThread
from ui.splash import DottedParticleSplash
from ui.control_panel import ControlPanelWindow

def main():
    print("[SYSTEM] Starting Avexia AirTouch AI - Commercial Cross-Platform Desktop Edition...")
    
    # Enable High DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Avexia AirTouch AI")
    
    # CRITICAL: Prevent app from quitting when windows are hidden/closed (System Tray mode)
    app.setQuitOnLastWindowClosed(False)

    # 1. Initialize Configuration & Autostart Managers
    config_mgr = ConfigManager()
    autostart_mgr = AutoStartManager()

    # 2. Start Headless Background AI Daemon Thread
    ai_service = AIServiceThread(config_mgr)
    ai_service.start()

    # 3. Initialize Control Panel GUI & Tray Icon
    control_panel = ControlPanelWindow(config_mgr, autostart_mgr, ai_service)

    # 4. Check if launched by OS Autostart (--startup / --background flag)
    is_startup_launch = "--startup" in sys.argv or "--background" in sys.argv

    # 5. Display 3D Dotted Particle Splash Screen
    splash = DottedParticleSplash(duration_ms=3500)
    
    def on_splash_finished():
        print("[SYSTEM] Splash animation finished. Background service is active.")
        if not is_startup_launch:
            control_panel.show_normal_and_raise()
        else:
            print("[SYSTEM] Startup launch mode: Control panel minimized to System Tray.")

    splash.finished.connect(on_splash_finished)
    splash.show()

    # 6. Execute Qt Event Loop
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
