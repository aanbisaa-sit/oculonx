"""Unit tests for person tracker."""

import pytest
from detectors.tracker import PersonTracker
from core.base import Detection


class TestPersonTracker:
    def test_create_track(self):
        tracker = PersonTracker({})
        det = Detection(bbox=(100, 100, 200, 200), confidence=0.9, class_name="person", class_id=0)
        result = tracker.update([det])
        assert len(result) == 1
        assert result[0].track_id is not None
    
    def test_iou_matching(self):
        tracker = PersonTracker({"iou_threshold": 0.3})
        det1 = Detection(bbox=(100, 100, 200, 200), confidence=0.9, class_name="person", class_id=0)
        tracker.update([det1])
        
        det2 = Detection(bbox=(105, 105, 205, 205), confidence=0.9, class_name="person", class_id=0)
        result = tracker.update([det2])
        
        assert result[0].track_id == det1.track_id
