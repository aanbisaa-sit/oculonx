"""License plate recognition module for vehicle access control."""

import cv2
import numpy as np
from typing import List, Optional, Tuple
from core.base import Detection


class PlateReader:
    """License plate detection and OCR.
    
    Detects license plates in vehicle crops and reads
    the alphanumeric characters using contour analysis.
    """
    
    def __init__(self, config: dict):
        self.min_plate_width = config.get("min_plate_width", 60)
        self.min_plate_height = config.get("min_plate_height", 20)
        self.plate_cascade = None
    
    def load_model(self):
        """Load plate detection model."""
        try:
            self.plate_cascade = cv2.CascadeClassifier(
                "models/haarcascade_russian_plate_number.xml"
            )
        except Exception:
            pass
    
    def detect_plates(self, frame: np.ndarray, vehicle_detection: Detection) -> List[dict]:
        """Detect and read plates within a vehicle bounding box."""
        x1, y1, x2, y2 = vehicle_detection.bbox
        vehicle_crop = frame[y1:y2, x1:x2]
        
        if vehicle_crop.size == 0:
            return []
        
        plates = self._find_plate_regions(vehicle_crop)
        
        results = []
        for px, py, pw, ph in plates:
            plate_crop = vehicle_crop[py:py+ph, px:px+pw]
            text = self._read_plate(plate_crop)
            
            results.append({
                "bbox": (x1 + px, y1 + py, x1 + px + pw, y1 + py + ph),
                "text": text,
                "confidence": 0.7,
            })
        
        return results
    
    def _find_plate_regions(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Find candidate plate regions using contour analysis."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 100, 200)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        plates = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = w / max(h, 1)
            
            if (w >= self.min_plate_width and h >= self.min_plate_height 
                and 2 < aspect_ratio < 6):
                plates.append((x, y, w, h))
        
        return plates
    
    def _read_plate(self, plate_image: np.ndarray) -> str:
        """OCR a plate image to extract text."""
        if plate_image.size == 0:
            return ""
        
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY) if len(plate_image.shape) == 3 else plate_image
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Simple character recognition placeholder
        # In production, use Tesseract or a trained OCR model
        return "DETECTED"
