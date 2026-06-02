"""Unit tests for detection modules."""

import pytest
import numpy as np
from core.base import Detection, FrameResult


class TestDetection:
    def test_detection_center(self):
        det = Detection(bbox=(100, 100, 200, 200), confidence=0.9, class_name="person", class_id=0)
        assert det.center == (150, 150)
    
    def test_detection_area(self):
        det = Detection(bbox=(0, 0, 100, 50), confidence=0.9, class_name="car", class_id=2)
        assert det.area == 5000
    
    def test_detection_dimensions(self):
        det = Detection(bbox=(50, 50, 150, 200), confidence=0.8, class_name="person", class_id=0)
        assert det.width == 100
        assert det.height == 150


class TestFrameResult:
    def test_person_count(self):
        detections = [
            Detection(bbox=(0,0,100,100), confidence=0.9, class_name="person", class_id=0),
            Detection(bbox=(200,200,300,300), confidence=0.8, class_name="person", class_id=0),
            Detection(bbox=(400,400,500,500), confidence=0.7, class_name="car", class_id=2),
        ]
        frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
        result = FrameResult(detections=detections, frame=frame, camera_id="cam_01",
                           frame_id=1, timestamp=0.0)
        assert result.person_count == 2
        assert result.vehicle_count == 1
