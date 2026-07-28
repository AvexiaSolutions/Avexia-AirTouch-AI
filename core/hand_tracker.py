import cv2
import math
import os
import urllib.request
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandTracker:
    """
    Core module for Hand Tracking using MediaPipe Tasks API (New Standard).
    Responsible for processing camera frames, detecting hand landmarks,
    and estimating basic hand-to-camera distance.
    """
    def __init__(self, mode=False, max_hands=1, detection_con=0.5, track_con=0.5):
        self.max_hands = max_hands
        
        # 1. Ensure the MediaPipe Model is downloaded
        self.model_path = "hand_landmarker.task"
        if not os.path.exists(self.model_path):
            print("[SYSTEM] Downloading Hand Landmarker AI Model (Please wait)...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            try:
                urllib.request.urlretrieve(url, self.model_path)
                print("[SYSTEM] Model downloaded successfully.")
            except Exception as e:
                print(f"[ERROR] Failed to download model: {e}")

        # 2. Setup the Tasks API detector
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=self.max_hands,
            min_hand_detection_confidence=detection_con,
            min_hand_presence_confidence=track_con,
            min_tracking_confidence=track_con
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.results = None
        
        # Define connections for drawing futuristic skeleton
        self.connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),       # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),       # Index
            (5, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (9, 13), (13, 14), (14, 15), (15, 16),# Ring
            (13, 17), (0, 17), (17, 18), (18, 19), (19, 20) # Pinky
        ]

    def find_hands(self, img, draw=True):
        """
        Process the BGR image, find hands using Tasks API, and optionally draw futuristic landmarks.
        """
        # Convert BGR to RGB and then to MediaPipe Image object
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Detect hands
        self.results = self.detector.detect(mp_image)

        if self.results.hand_landmarks and draw:
            for hand_landmarks in self.results.hand_landmarks:
                h, w, c = img.shape
                
                # Draw Connections (Glowing Blue Lines)
                for connection in self.connections:
                    idx1, idx2 = connection
                    lm1 = hand_landmarks[idx1]
                    lm2 = hand_landmarks[idx2]
                    x1, y1 = int(lm1.x * w), int(lm1.y * h)
                    x2, y2 = int(lm2.x * w), int(lm2.y * h)
                    cv2.line(img, (x1, y1), (x2, y2), (255, 150, 0), 2) # Cyan color in BGR
                
                # Draw Nodes (Glowing Cyan Circles)
                for lm in hand_landmarks:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(img, (cx, cy), 4, (0, 255, 255), cv2.FILLED) # Yellow inner
                    cv2.circle(img, (cx, cy), 6, (255, 150, 0), 1)          # Cyan outer glow

        return img

    def get_landmarks(self, img):
        """
        Extract coordinates of all 21 hand landmarks.
        Returns: List of [id, x, y]
        """
        lm_list = []
        if self.results and self.results.hand_landmarks:
            # Get the first hand
            my_hand = self.results.hand_landmarks[0]
            h, w, c = img.shape
            for id, lm in enumerate(my_hand):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
        return lm_list

    def estimate_distance(self, lm_list):
        """
        Estimate if the user is Too Close (< 30cm) or Too Far (> 1.5m).
        """
        if len(lm_list) != 21:
            return "UNKNOWN"
            
        x1, y1 = lm_list[0][1], lm_list[0][2]
        x2, y2 = lm_list[9][1], lm_list[9][2]
        
        distance_px = math.hypot(x2 - x1, y2 - y1)
        
        # Thresholds tuned for average webcam
        if distance_px > 250:
            return "TOO_CLOSE"
        elif distance_px < 40:
            return "TOO_FAR"
        else:
            return "OK"

    def draw_roi(self, img, roi_rect):
        """
        Draws the Region of Interest (ROI) box.
        """
        x, y, w, h = roi_rect
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(img, "Tracking Area", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        return img
