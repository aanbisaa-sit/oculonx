"""Zone-based intrusion detection with configurable boundaries.

Defines polygonal zones on camera views and detects when
objects enter or exit designated areas.
"""

import numpy as np
from typing import List, Dict, Tuple
from shapely.geometry import Polygon, Point
from core.base import Detection
from dataclasses import dataclass
import time


@dataclass
class ZoneEvent:
    """Event generated when an object interacts with a zone."""
    zone_name: str
    event_type: str  # "enter", "exit", "dwell"
    detection: Detection
    timestamp: float
    duration: float = 0.0


class Zone:
    """A polygonal detection zone on a camera view."""
    
    def __init__(self, name: str, points: List[List[int]], 
                 alert_classes: List[str] = None, dwell_threshold: float = 5.0):
        self.name = name
        self.points = points
        self.polygon = Polygon(points)
        self.alert_classes = alert_classes or ["person"]
        self.dwell_threshold = dwell_threshold
        self.objects_inside: Dict[int, float] = {}  # track_id -> enter_time
    
    def contains_point(self, x: int, y: int) -> bool:
        return self.polygon.contains(Point(x, y))
    
    def check_detection(self, detection: Detection) -> List[ZoneEvent]:
        """Check if a detection interacts with this zone."""
        events = []
        
        if detection.class_name not in self.alert_classes:
            return events
        
        cx, cy = detection.center
        is_inside = self.contains_point(cx, cy)
        track_id = detection.track_id
        
        if track_id is None:
            if is_inside:
                events.append(ZoneEvent(
                    zone_name=self.name, event_type="enter",
                    detection=detection, timestamp=time.time()
                ))
            return events
        
        was_inside = track_id in self.objects_inside
        
        if is_inside and not was_inside:
            self.objects_inside[track_id] = time.time()
            events.append(ZoneEvent(
                zone_name=self.name, event_type="enter",
                detection=detection, timestamp=time.time()
            ))
        elif not is_inside and was_inside:
            enter_time = self.objects_inside.pop(track_id)
            duration = time.time() - enter_time
            events.append(ZoneEvent(
                zone_name=self.name, event_type="exit",
                detection=detection, timestamp=time.time(), duration=duration
            ))
            if duration > self.dwell_threshold:
                events.append(ZoneEvent(
                    zone_name=self.name, event_type="dwell",
                    detection=detection, timestamp=time.time(), duration=duration
                ))
        
        return events


class ZoneManager:
    """Manages detection zones across multiple cameras."""
    
    def __init__(self):
        self.zones: Dict[str, List[Zone]] = {}
    
    def add_zone(self, camera_id: str, zone: Zone):
        if camera_id not in self.zones:
            self.zones[camera_id] = []
        self.zones[camera_id].append(zone)
    
    def check_detections(self, camera_id: str, detections: List[Detection]) -> List[ZoneEvent]:
        events = []
        for zone in self.zones.get(camera_id, []):
            for det in detections:
                events.extend(zone.check_detection(det))
        return events
    
    @classmethod
    def from_config(cls, cameras_config: list) -> "ZoneManager":
        manager = cls()
        for cam in cameras_config:
            cam_id = cam["id"]
            for zone_cfg in cam.get("zones", []):
                zone = Zone(
                    name=zone_cfg["name"],
                    points=zone_cfg["points"],
                    alert_classes=zone_cfg.get("alert_on", ["person"]),
                )
                manager.add_zone(cam_id, zone)
        return manager
