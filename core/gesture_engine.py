import math
import time
import cv2
import pyautogui

class GestureEngine:
    """
    Futuristic Gesture Recognition & Execution Engine for Avexia AirTouch AI Pro.
    Recognizes scale-invariant hand gestures to execute OS commands:
    - Thumb (4) + Index (8) short pinch -> Left Click
    - Thumb (4) + Index (8) held pinch -> Drag & Drop (mouseDown / mouseUp)
    - Thumb (4) + Middle (12) pinch     -> Right Click
    - Index (8) + Middle (12) extended vertical move -> Smooth Scrolling (Two-Finger Scroll)
    """
    def __init__(self, pinch_threshold=0.28, release_threshold=0.36, drag_delay=0.15):
        self.pinch_threshold = pinch_threshold      # Normalized distance threshold to trigger pinch
        self.release_threshold = release_threshold  # Hysteresis release threshold
        self.drag_delay = drag_delay                # Seconds to hold before entering drag mode
        
        # Gestures toggles
        self.left_click_enabled = True
        self.right_click_enabled = True
        self.drag_enabled = True
        self.scroll_enabled = True
        
        # State tracking
        self.is_index_pinched = False
        self.pinch_start_time = 0.0
        self.is_dragging = False
        
        self.last_right_click_time = 0.0
        self.right_click_debounce = 0.6
        self.last_action_time = 0.0
        
        # Two-Finger Scroll state
        self.last_scroll_y = None
        self.last_scroll_time = 0.0
        
        self.current_state_label = "IDLE"

    def set_params(self, click_delay=None, pinch_threshold=None, scroll_enabled=None,
                   left_enabled=None, right_enabled=None, drag_enabled=None):
        """Dynamically update Pro gesture settings from Control Panel."""
        if click_delay is not None:
            self.drag_delay = float(click_delay)
        if pinch_threshold is not None:
            self.pinch_threshold = float(pinch_threshold)
            self.release_threshold = max(0.30, self.pinch_threshold + 0.08)
        if scroll_enabled is not None:
            self.scroll_enabled = bool(scroll_enabled)
        if left_enabled is not None:
            self.left_click_enabled = bool(left_enabled)
        if right_enabled is not None:
            self.right_click_enabled = bool(right_enabled)
        if drag_enabled is not None:
            self.drag_enabled = bool(drag_enabled)

    def _calc_norm_distance(self, lm_list, idx1, idx2, hand_scale):
        """Calculate scale-invariant distance between two landmarks."""
        x1, y1 = lm_list[idx1][1], lm_list[idx1][2]
        x2, y2 = lm_list[idx2][1], lm_list[idx2][2]
        dist_px = math.hypot(x2 - x1, y2 - y1)
        return dist_px / hand_scale, (x1, y1), (x2, y2)

    def update(self, lm_list, img=None, execute_actions=True):
        """
        Evaluate hand landmarks for gestures and execute PyAutoGUI commands.
        Returns a dict describing current gesture status.
        """
        if not lm_list or len(lm_list) < 21:
            self.release()
            self.current_state_label = "IDLE"
            return {"status": "IDLE", "pinch_index": False, "pinch_middle": False, "is_dragging": False}

        # Calculate reference hand scale: Wrist (0) to MCP (9)
        wx, wy = lm_list[0][1], lm_list[0][2]
        mx, my = lm_list[9][1], lm_list[9][2]
        hand_scale = max(1.0, math.hypot(mx - wx, my - wy))
        
        # Check distances
        norm_dist_idx, pt4, pt8 = self._calc_norm_distance(lm_list, 4, 8, hand_scale)
        norm_dist_mid, _, pt12 = self._calc_norm_distance(lm_list, 4, 12, hand_scale)
        norm_dist_8_12, _, _ = self._calc_norm_distance(lm_list, 8, 12, hand_scale)

        now = time.time()
        
        # ----------------------------------------------------
        # 1. Left Click / Drag & Drop (Thumb + Index Tip)
        # ----------------------------------------------------
        if not self.is_index_pinched:
            if norm_dist_idx < self.pinch_threshold and self.left_click_enabled:
                self.is_index_pinched = True
                self.pinch_start_time = now
                self.current_state_label = "PINCH HOLD"
        else:
            # Check if held long enough to become Drag & Drop
            if not self.is_dragging and (now - self.pinch_start_time) >= self.drag_delay and self.drag_enabled:
                self.is_dragging = True
                self.current_state_label = "DRAGGING"
                if execute_actions:
                    pyautogui.mouseDown()
                    
            # Check for release
            if norm_dist_idx > self.release_threshold:
                if self.is_dragging:
                    self.is_dragging = False
                    if execute_actions:
                        pyautogui.mouseUp()
                    self.current_state_label = "DROP (RELEASED)"
                    self.last_action_time = now
                else:
                    # Quick pinch released -> Left Click
                    if execute_actions and self.left_click_enabled:
                        pyautogui.click()
                    self.current_state_label = "LEFT CLICK"
                    self.last_action_time = now
                self.is_index_pinched = False
                self.pinch_start_time = 0.0

        # ----------------------------------------------------
        # 2. Right Click (Thumb + Middle Tip)
        # ----------------------------------------------------
        pinch_middle = False
        if not self.is_index_pinched and not self.is_dragging:
            if norm_dist_mid < self.pinch_threshold and self.right_click_enabled:
                pinch_middle = True
                if (now - self.last_right_click_time) > self.right_click_debounce:
                    if execute_actions:
                        pyautogui.rightClick()
                    self.last_right_click_time = now
                    self.last_action_time = now
                    self.current_state_label = "RIGHT CLICK"

        # ----------------------------------------------------
        # 3. Two-Finger Vertical Scroll (Index + Middle extended together)
        # ----------------------------------------------------
        if not self.is_index_pinched and not self.is_dragging and not pinch_middle and self.scroll_enabled:
            # If fingers are close together and not pinching thumb
            if norm_dist_8_12 < 0.22 and norm_dist_idx > 0.45 and norm_dist_mid > 0.45:
                curr_y = (pt8[1] + pt12[1]) / 2.0
                if self.last_scroll_y is None:
                    self.last_scroll_y = curr_y
                elif (now - self.last_scroll_time) > 0.07:
                    dy = curr_y - self.last_scroll_y
                    if abs(dy) > 10.0:
                        scroll_steps = 1 if dy < 0 else -1  # Negative dy is moving UP screen
                        if execute_actions:
                            pyautogui.scroll(scroll_steps)
                        self.current_state_label = "SCROLLING UP" if scroll_steps > 0 else "SCROLLING DOWN"
                        self.last_action_time = now
                        self.last_scroll_time = now
                        self.last_scroll_y = curr_y
            else:
                self.last_scroll_y = None
        else:
            self.last_scroll_y = None

        # Update IDLE label if no active gestures and action display time expired
        if not self.is_index_pinched and not self.is_dragging and not pinch_middle:
            if self.current_state_label in ["LEFT CLICK", "RIGHT CLICK", "DROP (RELEASED)", "SCROLLING UP", "SCROLLING DOWN"]:
                if (now - self.last_action_time) > 0.6:
                    self.current_state_label = "IDLE"
            else:
                self.current_state_label = "IDLE"

        # ----------------------------------------------------
        # 4. Futuristic Visual Feedback on OpenCV Frame
        # ----------------------------------------------------
        if img is not None:
            if self.is_index_pinched or self.is_dragging:
                color = (0, 0, 255) if self.is_dragging else (0, 255, 255)
                cv2.line(img, pt4, pt8, color, 2)
                cx, cy = (pt4[0] + pt8[0]) // 2, (pt4[1] + pt8[1]) // 2
                cv2.circle(img, (cx, cy), 8, color, cv2.FILLED)
                cv2.circle(img, (cx, cy), 12, (255, 255, 255), 1)
            if pinch_middle:
                cv2.line(img, pt4, pt12, (0, 165, 255), 2)
                cx, cy = (pt4[0] + pt12[0]) // 2, (pt4[1] + pt12[1]) // 2
                cv2.circle(img, (cx, cy), 8, (0, 165, 255), cv2.FILLED)
            if self.current_state_label.startswith("SCROLL"):
                cv2.line(img, pt8, pt12, (0, 255, 100), 2)
                cx, cy = (pt8[0] + pt12[0]) // 2, (pt8[1] + pt12[1]) // 2
                cv2.circle(img, (cx, cy), 8, (0, 255, 100), cv2.FILLED)

        return {
            "status": self.current_state_label,
            "pinch_index": self.is_index_pinched,
            "pinch_middle": pinch_middle,
            "is_dragging": self.is_dragging
        }

    def release(self):
        """Safely release any held mouse buttons."""
        if self.is_dragging:
            pyautogui.mouseUp()
            self.is_dragging = False
        self.is_index_pinched = False
        self.pinch_start_time = 0.0
        self.last_scroll_y = None
        self.current_state_label = "IDLE"
