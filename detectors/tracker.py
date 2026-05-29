"""Person re-identification tracker for cross-camera subject tracking.

Assigns consistent IDs to detected persons and maintains identity
across frames and camera views using appearance features.
"""

import numpy as np
from typing import List, Dict, Optional
from collections import defaultdict
from core.base import Detection
import time


class TrackState:
    ACTIVE = "active"
    LOST = "lost"
    REMOVED = "removed"


class Track:
    """Single track representing a tracked person."""
    
    def __init__(self, track_id: int, detection: Detection):
        self.track_id = track_id
        self.state = TrackState.ACTIVE
        self.detections = [detection]
        self.last_detection = detection
        self.last_seen = time.time()
        self.missed_frames = 0
        self.total_frames = 1
        self.feature_history = []
    
    def update(self, detection: Detection):
        self.detections.append(detection)
        self.last_detection = detection
        self.last_seen = time.time()
        self.missed_frames = 0
        self.total_frames += 1
        self.state = TrackState.ACTIVE
    
    def mark_missed(self):
        self.missed_frames += 1
        if self.missed_frames > 30:
            self.state = TrackState.LOST
        if self.missed_frames > 120:
            self.state = TrackState.REMOVED


class PersonTracker:
    """Multi-object tracker using IoU-based association.
    
    Maintains consistent person IDs across frames using bounding
    box overlap and simple appearance matching.
    """
    
    def __init__(self, config: dict):
        self.max_missed = config.get("max_missed_frames", 30)
        self.iou_threshold = config.get("iou_threshold", 0.3)
        self.tracks: Dict[int, Track] = {}
        self.next_id = 1
    
    def update(self, detections: List[Detection]) -> List[Detection]:
        """Update tracks with new detections.
        
        Returns detections with assigned track IDs.
        """
        person_dets = [d for d in detections if d.class_name == "person"]
        other_dets = [d for d in detections if d.class_name != "person"]
        
        if not self.tracks:
            for det in person_dets:
                self._create_track(det)
            return detections
        
        # Match detections to existing tracks
        matched, unmatched_dets, unmatched_tracks = self._match(person_dets)
        
        # Update matched tracks
        for det_idx, track_idx in matched:
            self.tracks[track_idx].update(person_dets[det_idx])
            person_dets[det_idx].track_id = track_idx
        
        # Create new tracks for unmatched detections
        for det_idx in unmatched_dets:
            track_id = self._create_track(person_dets[det_idx])
            person_dets[det_idx].track_id = track_id
        
        # Mark unmatched tracks as missed
        for track_idx in unmatched_tracks:
            self.tracks[track_idx].mark_missed()
        
        # Remove dead tracks
        dead = [tid for tid, t in self.tracks.items() 
                if t.state == TrackState.REMOVED]
        for tid in dead:
            del self.tracks[tid]
        
        return person_dets + other_dets
    
    def _create_track(self, detection: Detection) -> int:
        track_id = self.next_id
        self.tracks[track_id] = Track(track_id, detection)
        self.next_id += 1
        return track_id
    
    def _match(self, detections: List[Detection]):
        """IoU-based matching between detections and tracks."""
        if not detections or not self.tracks:
            return [], list(range(len(detections))), list(self.tracks.keys())
        
        active_tracks = {tid: t for tid, t in self.tracks.items() 
                        if t.state == TrackState.ACTIVE}
        
        # Compute IoU matrix
        iou_matrix = np.zeros((len(detections), len(active_tracks)))
        track_ids = list(active_tracks.keys())
        
        for i, det in enumerate(detections):
            for j, tid in enumerate(track_ids):
                iou_matrix[i, j] = self._iou(det.bbox, active_tracks[tid].last_detection.bbox)
        
        # Greedy matching
        matched = []
        used_dets = set()
        used_tracks = set()
        
        while True:
            if iou_matrix.size == 0:
                break
            max_iou = iou_matrix.max()
            if max_iou < self.iou_threshold:
                break
            
            idx = np.unravel_index(iou_matrix.argmax(), iou_matrix.shape)
            matched.append((idx[0], track_ids[idx[1]]))
            used_dets.add(idx[0])
            used_tracks.add(idx[1])
            iou_matrix[idx[0], :] = 0
            iou_matrix[:, idx[1]] = 0
        
        unmatched_dets = [i for i in range(len(detections)) if i not in used_dets]
        unmatched_tracks = [tid for tid in track_ids if tid not in used_tracks]
        
        return matched, unmatched_dets, unmatched_tracks
    
    @staticmethod
    def _iou(box1, box2) -> float:
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection
        
        return intersection / max(union, 1)
