"""Unit tests for zone-based detection."""

import pytest
from pipeline.zones import Zone, ZoneManager
from core.base import Detection


class TestZone:
    def test_zone_contains_point(self):
        zone = Zone("test_zone", [[0, 0], [100, 0], [100, 100], [0, 100]])
        assert zone.contains_point(50, 50) == True
        assert zone.contains_point(150, 150) == False
    
    def test_zone_enter_event(self):
        zone = Zone("entry", [[0, 0], [200, 0], [200, 200], [0, 200]])
        det = Detection(bbox=(80, 80, 120, 120), confidence=0.9, class_name="person", class_id=0, track_id=1)
        events = zone.check_detection(det)
        assert len(events) == 1
        assert events[0].event_type == "enter"


class TestZoneManager:
    def test_from_config(self):
        config = [{
            "id": "cam_01",
            "zones": [{"name": "entry", "points": [[0,0],[100,0],[100,100],[0,100]], "alert_on": ["person"]}]
        }]
        manager = ZoneManager.from_config(config)
        assert "cam_01" in manager.zones
