"""RTSP/RTMP stream reader with buffering and reconnection.

Handles connection to IP cameras and video streams with automatic
reconnection, frame buffering, and timestamp synchronization.
"""

import cv2
import numpy as np
import threading
import time
from typing import Optional, Callable
from collections import deque


class StreamReader:
    """Threaded video stream reader with automatic reconnection.
    
    Reads frames from RTSP/RTMP/HTTP streams in a background thread
    and provides the latest frame on demand.
    
    Usage:
        reader = StreamReader("rtsp://192.168.1.100:554/stream1", buffer_size=30)
        reader.start()
        frame = reader.read()
        reader.stop()
    """
    
    def __init__(self, url: str, buffer_size: int = 30, reconnect_delay: float = 5.0):
        self.url = url
        self.buffer_size = buffer_size
        self.reconnect_delay = reconnect_delay
        
        self.frame_buffer = deque(maxlen=buffer_size)
        self.latest_frame = None
        self.is_running = False
        self.is_connected = False
        self.frame_count = 0
        self.fps = 0.0
        self.last_frame_time = 0.0
        
        self._thread = None
        self._lock = threading.Lock()
        self._cap = None
    
    def start(self):
        """Start the stream reader thread."""
        if self.is_running:
            return
        
        self.is_running = True
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()
    
    def stop(self):
        """Stop the stream reader."""
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=5.0)
        if self._cap:
            self._cap.release()
    
    def read(self) -> Optional[np.ndarray]:
        """Read the latest frame (non-blocking)."""
        with self._lock:
            return self.latest_frame.copy() if self.latest_frame is not None else None
    
    def read_buffered(self, count: int = 1) -> list:
        """Read multiple recent frames from buffer."""
        with self._lock:
            frames = list(self.frame_buffer)[-count:]
        return [f.copy() for f in frames]
    
    def get_status(self) -> dict:
        return {
            "url": self.url,
            "is_running": self.is_running,
            "is_connected": self.is_connected,
            "frame_count": self.frame_count,
            "fps": round(self.fps, 1),
            "buffer_size": len(self.frame_buffer),
        }
    
    def _read_loop(self):
        """Main reading loop running in background thread."""
        fps_counter = 0
        fps_start = time.time()
        
        while self.is_running:
            if not self._connect():
                time.sleep(self.reconnect_delay)
                continue
            
            ret, frame = self._cap.read()
            
            if not ret or frame is None:
                self.is_connected = False
                continue
            
            with self._lock:
                self.latest_frame = frame
                self.frame_buffer.append(frame)
                self.frame_count += 1
                self.last_frame_time = time.time()
            
            fps_counter += 1
            elapsed = time.time() - fps_start
            if elapsed >= 1.0:
                self.fps = fps_counter / elapsed
                fps_counter = 0
                fps_start = time.time()
    
    def _connect(self) -> bool:
        """Establish connection to the stream."""
        if self.is_connected and self._cap is not None:
            return True
        
        try:
            self._cap = cv2.VideoCapture(self.url)
            if self._cap.isOpened():
                self.is_connected = True
                return True
        except Exception as e:
            pass
        
        self.is_connected = False
        return False
