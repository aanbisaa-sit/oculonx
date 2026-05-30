"""Event scheduler and timeline manager for surveillance events."""

import time
from typing import Dict, List, Optional
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SurveillanceEvent:
    """A surveillance event in the timeline."""
    event_id: str
    event_type: str
    camera_id: str
    timestamp: float
    description: str
    severity: str = "info"  # info, warning, critical
    metadata: dict = field(default_factory=dict)
    acknowledged: bool = False


class EventTimeline:
    """Manages the timeline of surveillance events.
    
    Provides event storage, querying, and statistics for
    the monitoring dashboard.
    """
    
    def __init__(self, max_events: int = 10000):
        self.events: deque = deque(maxlen=max_events)
        self.event_counter = 0
        self.counters: Dict[str, int] = {}
    
    def add_event(self, event_type: str, camera_id: str, 
                  description: str, severity: str = "info",
                  metadata: dict = None) -> SurveillanceEvent:
        self.event_counter += 1
        event = SurveillanceEvent(
            event_id=f"evt_{self.event_counter:06d}",
            event_type=event_type,
            camera_id=camera_id,
            timestamp=time.time(),
            description=description,
            severity=severity,
            metadata=metadata or {},
        )
        self.events.append(event)
        self.counters[event_type] = self.counters.get(event_type, 0) + 1
        return event
    
    def get_recent(self, count: int = 50, severity: str = None) -> List[SurveillanceEvent]:
        events = list(self.events)
        if severity:
            events = [e for e in events if e.severity == severity]
        return events[-count:]
    
    def get_by_camera(self, camera_id: str, count: int = 50) -> List[SurveillanceEvent]:
        return [e for e in self.events if e.camera_id == camera_id][-count:]
    
    def get_stats(self) -> dict:
        return {
            "total_events": len(self.events),
            "event_types": dict(self.counters),
            "latest_event": self.events[-1].event_id if self.events else None,
        }
