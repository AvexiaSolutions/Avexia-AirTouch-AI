import os
import sys

class AutoStartManager:
    """
    Cross-platform OS Startup (Autostart) Manager for Avexia AirTouch AI.
    Supports Windows (Registry), macOS (LaunchAgent), and Linux (XDG Autostart).
    """
    def __init__(self, app_name="AvexiaAirTouchAI", exec_path=None):
        self.app_name = app_name
        if exec_path:
            self.exec_path = exec_path
        else:
            # Use current Python executable and app.py
            root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            app_script = os.path.join(root_dir, "app.py")
            self.exec_path = f'"{sys.executable}" "{app_script}"'
            
        self.platform = sys.platform

    def is_enabled(self):
        """Check if startup entry exists."""
        try:
            if self.platform.startswith("win"):
                import winreg
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0, winreg.KEY_READ
                )
                try:
                    val, _ = winreg.QueryValueEx(key, self.app_name)
                    winreg.CloseKey(key)
                    return True
                except FileNotFoundError:
                    winreg.CloseKey(key)
                    return False
            elif self.platform == "darwin":
                plist_path = os.path.expanduser(f"~/Library/LaunchAgents/com.{self.app_name.lower()}.plist")
                return os.path.exists(plist_path)
            elif self.platform.startswith("linux"):
                desktop_path = os.path.expanduser(f"~/.config/autostart/{self.app_name.lower()}.desktop")
                return os.path.exists(desktop_path)
        except Exception as e:
            print(f"[WARN] Failed to check autostart status: {e}")
        return False

    def enable(self):
        """Enable run on OS startup."""
        try:
            if self.platform.startswith("win"):
                import winreg
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0, winreg.KEY_SET_VALUE
                )
                winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, self.exec_path)
                winreg.CloseKey(key)
                print("[SYSTEM] Autostart enabled via Windows Registry.")
                return True
            elif self.platform == "darwin":
                launch_dir = os.path.expanduser("~/Library/LaunchAgents")
                os.makedirs(launch_dir, exist_ok=True)
                plist_path = os.path.join(launch_dir, f"com.{self.app_name.lower()}.plist")
                plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.{self.app_name.lower()}</string>
    <key>ProgramArguments</key>
    <array>
        <string>{sys.executable}</string>
        <string>{os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app.py"))}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>"""
                with open(plist_path, "w", encoding="utf-8") as f:
                    f.write(plist_content)
                print("[SYSTEM] Autostart enabled via macOS LaunchAgent.")
                return True
            elif self.platform.startswith("linux"):
                autostart_dir = os.path.expanduser("~/.config/autostart")
                os.makedirs(autostart_dir, exist_ok=True)
                desktop_path = os.path.join(autostart_dir, f"{self.app_name.lower()}.desktop")
                desktop_content = f"""[Desktop Entry]
Type=Application
Name=Avexia AirTouch AI
Exec={self.exec_path}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
"""
                with open(desktop_path, "w", encoding="utf-8") as f:
                    f.write(desktop_content)
                print("[SYSTEM] Autostart enabled via Linux XDG Autostart.")
                return True
        except Exception as e:
            print(f"[ERROR] Failed to enable autostart: {e}")
            return False

    def disable(self):
        """Disable run on OS startup."""
        try:
            if self.platform.startswith("win"):
                import winreg
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0, winreg.KEY_SET_VALUE
                )
                try:
                    winreg.DeleteValue(key, self.app_name)
                    print("[SYSTEM] Autostart removed from Windows Registry.")
                except FileNotFoundError:
                    pass
                winreg.CloseKey(key)
                return True
            elif self.platform == "darwin":
                plist_path = os.path.expanduser(f"~/Library/LaunchAgents/com.{self.app_name.lower()}.plist")
                if os.path.exists(plist_path):
                    os.remove(plist_path)
                print("[SYSTEM] Autostart LaunchAgent removed.")
                return True
            elif self.platform.startswith("linux"):
                desktop_path = os.path.expanduser(f"~/.config/autostart/{self.app_name.lower()}.desktop")
                if os.path.exists(desktop_path):
                    os.remove(desktop_path)
                print("[SYSTEM] Autostart .desktop file removed.")
                return True
        except Exception as e:
            print(f"[ERROR] Failed to disable autostart: {e}")
            return False
