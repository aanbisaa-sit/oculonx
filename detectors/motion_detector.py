"""Motion detection engine using background subtraction.

Detects moving objects by analyzing frame-to-frame differences
against an adaptive background model.
"""

import cv2
import numpy as np
from typing import List, Tuple
from core.base import BaseDetector, Detection


class MotionDetector(BaseDetector):
    """Background subtraction-based motion detector.
    
    Uses OpenCV's MOG2 or KNN background subtractor with
    morphological operations for noise reduction.
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.method = config.get("method", "mog2")
        self.min_area = config.get("min_area", 500)
        self.dilate_iterations = config.get("dilate_iterations", 3)
        self.blur_size = config.get("blur_size", 21)
        self.threshold = config.get("threshold", 25)
        self.bg_subtractor = None
    
    def load_model(self):
        """Initialize background subtractor."""
        if self.method == "mog2":
            self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
                history=500, varThreshold=50, detectShadows=True
            )
        else:
            self.bg_subtractor = cv2.createBackgroundSubtractorKNN(
                history=500, dist2Threshold=400, detectShadows=True
            )
        self._is_loaded = True
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect motion in a frame.
        
        Returns bounding boxes around regions with significant motion.
        """
        if not self._is_loaded:
            self.load_model()
        
        # Apply background subtraction
        mask = self.bg_subtractor.apply(frame)
        
        # Remove shadows (value 127 in MOG2)
        mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)[1]
        
        # Morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.dilate(mask, kernel, iterations=self.dilate_iterations)
        mask = cv2.erode(mask, kernel, iterations=1)
        mask = cv2.GaussianBlur(mask, (self.blur_size, self.blur_size), 0)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < self.min_area:
                continue
            
            x, y, w, h = cv2.boundingRect(contour)
            confidence = min(area / 10000.0, 1.0)
            
            detections.append(Detection(
                bbox=(x, y, x + w, y + h),
                confidence=confidence,
                class_name="motion",
                class_id=-1,
            ))
        
        return detections
