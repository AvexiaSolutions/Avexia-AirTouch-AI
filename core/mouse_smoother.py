import pyautogui
import math
import time

try:
    from screeninfo import get_monitors
    _HAS_SCREENINFO = True
except ImportError:
    _HAS_SCREENINFO = False

# Ensure PyAutoGUI does not block or throw exceptions on corners
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

class MouseSmoother:
    """
    Futuristic Mouse Controller & Smoother for Avexia AirTouch AI.
    Maps hand coordinates within a Region of Interest (ROI) to screen pixels,
    applies dynamic Exponential Moving Average (EMA) smoothing to eliminate webcam jitter,
    and moves the operating system cursor smoothly in real time.
    """
    def __init__(self, min_alpha=0.06, max_alpha=0.35, deadzone=3.0):
        self.min_alpha = min_alpha      # Strong smoothing for fine/slow movements
        self.max_alpha = max_alpha      # Fast response for quick movements
        self.deadzone = deadzone        # Ignore jitter movements smaller than this (pixels)
        
        self.prev_x = None
        self.prev_y = None
        
        # Detect primary screen resolution
        self.screen_w, self.screen_h = self._get_screen_size()
        print(f"[SYSTEM] MouseSmoother initialized. Display resolution: {self.screen_w}x{self.screen_h}")

    def _get_screen_size(self):
        """Get primary monitor width and height."""
        if _HAS_SCREENINFO:
            try:
                for m in get_monitors():
                    if m.is_primary:
                        return m.width, m.height
                # Fallback to first monitor if primary flag not set
                monitors = get_monitors()
                if monitors:
                    return monitors[0].width, monitors[0].height
            except Exception as e:
                print(f"[WARN] screeninfo detection failed ({e}). Falling back to pyautogui.")
        
        size = pyautogui.size()
        return size[0], size[1]

    def map_coordinates(self, cx, cy, roi_rect):
        """
        Map camera ROI coordinates (cx, cy) to screen pixel coordinates.
        roi_rect: (roi_x, roi_y, roi_w, roi_h)
        """
        roi_x, roi_y, roi_w, roi_h = roi_rect
        
        # Clamp camera coordinates to within ROI bounds
        clamped_x = max(roi_x, min(roi_x + roi_w, cx))
        clamped_y = max(roi_y, min(roi_y + roi_h, cy))
        
        # Normalize to [0.0, 1.0]
        norm_x = (clamped_x - roi_x) / float(roi_w)
        norm_y = (clamped_y - roi_y) / float(roi_h)
        
        # Map to screen dimensions
        target_x = int(norm_x * self.screen_w)
        target_y = int(norm_y * self.screen_h)
        
        # Clamp to valid screen pixel range
        target_x = max(0, min(self.screen_w - 1, target_x))
        target_y = max(0, min(self.screen_h - 1, target_y))
        
        return target_x, target_y

    def update(self, cx, cy, roi_rect, move_cursor=True):
        """
        Update cursor position using dynamic EMA smoothing.
        Returns the smoothed screen coordinate (smooth_x, smooth_y).
        """
        target_x, target_y = self.map_coordinates(cx, cy, roi_rect)
        
        # Initialize previous coordinates on first frame
        if self.prev_x is None or self.prev_y is None:
            self.prev_x = float(target_x)
            self.prev_y = float(target_y)
            if move_cursor:
                pyautogui.moveTo(target_x, target_y)
            return int(self.prev_x), int(self.prev_y)
            
        # Calculate distance from current cursor to target
        dist = math.hypot(target_x - self.prev_x, target_y - self.prev_y)
        
        # Deadzone check: prevent micro-tremor drifting
        if dist < self.deadzone:
            return int(self.prev_x), int(self.prev_y)
            
        # Dynamic alpha calculation:
        # Distance range: [15px, 80px] -> maps to [min_alpha, max_alpha]
        low_thresh = 15.0
        high_thresh = 80.0
        if dist <= low_thresh:
            alpha = self.min_alpha
        elif dist >= high_thresh:
            alpha = self.max_alpha
        else:
            factor = (dist - low_thresh) / (high_thresh - low_thresh)
            alpha = self.min_alpha + factor * (self.max_alpha - self.min_alpha)
            
        # Apply Exponential Moving Average (EMA)
        smooth_x = self.prev_x + (target_x - self.prev_x) * alpha
        smooth_y = self.prev_y + (target_y - self.prev_y) * alpha
        
        self.prev_x = smooth_x
        self.prev_y = smooth_y
        
        if move_cursor:
            pyautogui.moveTo(int(smooth_x), int(smooth_y))
            
        return int(smooth_x), int(smooth_y)

    def reset(self):
        """Reset smoothing state."""
        self.prev_x = None
        self.prev_y = None
