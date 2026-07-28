import time
import cv2
import sys
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QImage

from core.hand_tracker import HandTracker
from core.mouse_smoother import MouseSmoother
from core.gesture_engine import GestureEngine
from core.config_manager import ConfigManager

class AIServiceThread(QThread):
    """
    Headless Background AI Engine (Daemon Thread) for Avexia AirTouch AI Pro.
    Supports dynamic Camera Switching (DroidCam Wi-Fi Stream / USB Webcam Index),
    real-time parameter updates, and auto-reconnection.
    """
    frame_ready = pyqtSignal(QImage)
    status_updated = pyqtSignal(str, str) # (Control Mode, Distance/Gesture Status)
    camera_status = pyqtSignal(bool, str) # (Connected bool, Message)

    def __init__(self, config_manager: ConfigManager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.running = False
        self.preview_enabled = False
        self._need_camera_reconnect = False

    def set_preview_enabled(self, enabled: bool):
        self.preview_enabled = enabled

    def trigger_camera_reconnect(self):
        """Called by GUI when user changes camera source or DroidCam URL."""
        self._need_camera_reconnect = True

    def run(self):
        self.running = True
        print("[SERVICE] Starting Avexia AirTouch AI Pro Background Daemon...")

        tracker = HandTracker(detection_con=0.8, max_hands=1)
        mouse_smoother = MouseSmoother()
        gesture_engine = GestureEngine()

        cam_width, cam_height = 640, 480
        cap = self._open_configured_camera(cam_width, cam_height)

        while self.running:
            # Check if camera switch was requested
            if self._need_camera_reconnect:
                self._need_camera_reconnect = False
                if cap:
                    cap.release()
                self.camera_status.emit(False, "Connecting to new camera...")
                cap = self._open_configured_camera(cam_width, cam_height)

            if not cap or not cap.isOpened():
                self.camera_status.emit(False, "Camera Disconnected - Retrying...")
                time.sleep(1.5)
                cap = self._open_configured_camera(cam_width, cam_height)
                continue

            success, img = cap.read()
            if not success or img is None:
                time.sleep(0.05)
                continue

            mouse_enabled = self.config.get("mouse_enabled", True)
            
            # Update smoothing params from config
            min_alpha = self.config.get("min_alpha", 0.06)
            max_alpha = self.config.get("max_alpha", 0.35)
            deadzone = self.config.get("deadzone", 3.0)
            mouse_smoother.min_alpha = min_alpha
            mouse_smoother.max_alpha = max_alpha
            mouse_smoother.deadzone = deadzone

            # Update gesture engine params from config
            gesture_engine.set_params(
                click_delay=self.config.get("click_delay", 0.15),
                pinch_threshold=self.config.get("pinch_threshold", 0.28),
                scroll_enabled=self.config.get("scroll_enabled", True),
                left_enabled=self.config.get("left_click_enabled", True),
                right_enabled=self.config.get("right_click_enabled", True),
                drag_enabled=self.config.get("drag_enabled", True)
            )

            # 1. Hand Tracking & Landmarking
            img = tracker.find_hands(img, draw=self.preview_enabled)
            lm_list = tracker.get_landmarks(img)
            
            # Load ROI bounding box from config
            roi_left = self.config.get("roi_left", 100)
            roi_top = self.config.get("roi_top", 80)
            roi_right = self.config.get("roi_right", 540)
            roi_bottom = self.config.get("roi_bottom", 280)
            roi_rect = (roi_left, roi_top, roi_right - roi_left, roi_bottom - roi_top)

            if self.preview_enabled:
                img = tracker.draw_roi(img, roi_rect)

            dist_status = "UNKNOWN"
            control_mode = "ON" if mouse_enabled else "PAUSED"

            if len(lm_list) != 0:
                dist_status = tracker.estimate_distance(lm_list)
                idx8_x, idx8_y = lm_list[8][1], lm_list[8][2]

                if dist_status == "OK" and mouse_enabled:
                    mouse_smoother.update(idx8_x, idx8_y, roi_rect, move_cursor=True)
                    res = gesture_engine.update(lm_list, img if self.preview_enabled else None, execute_actions=True)
                    if res["status"] != "IDLE":
                        dist_status = res["status"]
                else:
                    gesture_engine.release()
                    if not mouse_enabled:
                        control_mode = "PAUSED"
                    else:
                        control_mode = f"WARN: {dist_status}"
            else:
                gesture_engine.release()
                dist_status = "NO HAND"

            self.status_updated.emit(control_mode, dist_status)

            if self.preview_enabled:
                rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_img.shape
                bytes_per_line = ch * w
                qimg = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
                self.frame_ready.emit(qimg.copy())

            time.sleep(0.01)

        print("[SERVICE] Shutting down AI Background Daemon...")
        gesture_engine.release()
        if cap:
            cap.release()

    def _open_configured_camera(self, width, height):
        cam_type = self.config.get("camera_type", "INDEX")
        is_macos = (sys.platform == "darwin")

        if cam_type == "URL":
            url = self.config.get("camera_url", "http://192.168.1.100:4747/video")
            print(f"[SERVICE] Connecting to DroidCam Wi-Fi stream: {url}")
            cap = cv2.VideoCapture(url)
            if cap.isOpened():
                for _ in range(5):
                    ret, f = cap.read()
                if ret and f is not None:
                    self.camera_status.emit(True, f"Connected to DroidCam ({url})")
                    return cap
                cap.release()
            print("[SERVICE WARN] DroidCam URL failed. Trying local camera fallback...")

        cam_idx = self.config.get("camera_index", 0)
        for attempt_idx in [cam_idx, 0, 1]:
            cap = cv2.VideoCapture(attempt_idx)
            if cap.isOpened():
                if not is_macos:
                    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
                cap.set(3, width)
                cap.set(4, height)
                for _ in range(5):
                    ret, f = cap.read()
                if ret and f is not None:
                    self.camera_status.emit(True, f"Connected to Camera Index {attempt_idx}")
                    return cap
                cap.release()

        self.camera_status.emit(False, "No Camera Available")
        return None

    def stop(self):
        self.running = False
        self.wait()
