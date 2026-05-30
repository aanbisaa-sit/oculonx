"""Motion-triggered recording system.

Records video clips only when motion or events are detected,
saving storage compared to continuous recording.
"""

import cv2
import os
import time
import threading
from typing import Optional
from datetime import datetime
from collections import deque


class EventRecorder:
    """Records video clips triggered by detection events.
    
    Maintains a pre-event buffer so recordings capture context
    before the triggering event occurred.
    """
    
    def __init__(self, config: dict):
        self.output_dir = config.get("storage_path", "./recordings")
        self.format = config.get("format", "mp4")
        self.codec = config.get("codec", "mp4v")
        self.pre_seconds = config.get("pre_event_seconds", 5)
        self.post_seconds = config.get("post_event_seconds", 10)
        self.fps = config.get("fps", 15)
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.pre_buffer = deque(maxlen=self.pre_seconds * self.fps)
        self.active_writer: Optional[cv2.VideoWriter] = None
        self.is_recording = False
        self.current_file = None
        self.record_end_time = 0.0
        self._lock = threading.Lock()
        self.total_recordings = 0
    
    def feed_frame(self, frame):
        """Feed frames to the pre-event buffer."""
        self.pre_buffer.append(frame.copy())
    
    def trigger(self, event_type: str = "motion", camera_id: str = "cam_01"):
        """Start recording due to an event."""
        with self._lock:
            if self.is_recording:
                self.record_end_time = time.time() + self.post_seconds
                return self.current_file
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{camera_id}_{event_type}_{timestamp}.{self.format}"
            filepath = os.path.join(self.output_dir, filename)
            
            h, w = self.pre_buffer[-1].shape[:2] if self.pre_buffer else (1080, 1920)
            fourcc = cv2.VideoWriter_fourcc(*self.codec)
            self.active_writer = cv2.VideoWriter(filepath, fourcc, self.fps, (w, h))
            
            # Write pre-event buffer
            for buffered_frame in self.pre_buffer:
                self.active_writer.write(buffered_frame)
            
            self.is_recording = True
            self.current_file = filepath
            self.record_end_time = time.time() + self.post_seconds
            self.total_recordings += 1
            
            return filepath
    
    def write_frame(self, frame):
        """Write a frame to active recording."""
        with self._lock:
            if self.is_recording and self.active_writer:
                self.active_writer.write(frame)
                
                if time.time() >= self.record_end_time:
                    self._stop_recording()
    
    def _stop_recording(self):
        if self.active_writer:
            self.active_writer.release()
            self.active_writer = None
        self.is_recording = False
    
    def stop(self):
        """Force stop any active recording."""
        with self._lock:
            self._stop_recording()
    
    def get_stats(self) -> dict:
        return {
            "is_recording": self.is_recording,
            "total_recordings": self.total_recordings,
            "current_file": self.current_file,
            "output_dir": self.output_dir,
        }
