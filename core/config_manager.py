import json
import os

CONFIG_FILE = "ai_mouse_config.json"

DEFAULT_CONFIG = {
    "mouse_enabled": True,
    "preview_enabled": False,
    "min_alpha": 0.06,
    "max_alpha": 0.35,
    "deadzone": 3.0,
    "camera_type": "INDEX",       # "INDEX" (USB/Webcam) or "URL" (DroidCam Wi-Fi HTTP Stream)
    "camera_index": 0,            # Camera index 0, 1, or 2
    "camera_url": "http://192.168.1.100:4747/video",  # Standard DroidCam stream URL
    "click_delay": 0.15,          # Seconds before hold becomes Drag & Drop
    "pinch_threshold": 0.28,      # Pinch sensitivity distance threshold
    "scroll_enabled": True,       # Enable two-finger vertical scrolling
    "left_click_enabled": True,
    "right_click_enabled": True,
    "drag_enabled": True,
    "autostart_enabled": False,
    "roi_top": 80,
    "roi_bottom": 280,
    "roi_left": 100,
    "roi_right": 540
}

class ConfigManager:
    """
    Manages persistent configuration for Avexia AirTouch AI Pro.
    Saves and loads settings to/from ai_mouse_config.json.
    """
    def __init__(self, config_path=CONFIG_FILE):
        self.config_path = config_path
        self.config = self.load()

    def load(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    merged = DEFAULT_CONFIG.copy()
                    merged.update(data)
                    return merged
            except Exception as e:
                print(f"[WARN] Could not read config ({e}), using default.")
        return DEFAULT_CONFIG.copy()

    def save(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"[ERROR] Could not save config: {e}")

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
        self.save()

    def reset_to_defaults(self):
        self.config = DEFAULT_CONFIG.copy()
        self.save()
