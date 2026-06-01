"""Person counting and traffic flow analytics."""

import time
from typing import Dict, List, Tuple
from collections import defaultdict, deque
from core.base import Detection


class LineCrossingCounter:
    """Counts objects crossing a virtual line.
    
    Useful for counting people entering/exiting through
    doorways, corridors, or any defined boundary.
    """
    
    def __init__(self, line_start: Tuple[int, int], line_end: Tuple[int, int],
                 direction: str = "both"):
        self.line_start = line_start
        self.line_end = line_end
        self.direction = direction
        self.count_in = 0
        self.count_out = 0
        self.positions: Dict[int, deque] = defaultdict(lambda: deque(maxlen=10))
    
    def update(self, detections: List[Detection]) -> Dict[str, int]:
        """Update counter with new detections."""
        for det in detections:
            if det.track_id is None:
                continue
            
            cx, cy = det.center
            self.positions[det.track_id].append((cx, cy, time.time()))
            
            if len(self.positions[det.track_id]) >= 2:
                self._check_crossing(det.track_id)
        
        return {"in": self.count_in, "out": self.count_out, "total": self.count_in + self.count_out}
    
    def _check_crossing(self, track_id: int):
        positions = self.positions[track_id]
        prev = positions[-2]
        curr = positions[-1]
        
        prev_side = self._point_side(prev[0], prev[1])
        curr_side = self._point_side(curr[0], curr[1])
        
        if prev_side != curr_side:
            if curr_side > 0:
                self.count_in += 1
            else:
                self.count_out += 1
    
    def _point_side(self, x: int, y: int) -> int:
        x1, y1 = self.line_start
        x2, y2 = self.line_end
        return (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
    
    def get_stats(self) -> dict:
        return {"in": self.count_in, "out": self.count_out, "total": self.count_in + self.count_out}


class ZoneOccupancyCounter:
    """Counts people in defined zones over time."""
    
    def __init__(self):
        self.zone_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    
    def update(self, camera_id: str, zone_name: str, count: int):
        self.zone_counts[camera_id][zone_name] = count
    
    def get_counts(self, camera_id: str = None) -> dict:
        if camera_id:
            return dict(self.zone_counts.get(camera_id, {}))
        return {k: dict(v) for k, v in self.zone_counts.items()}
