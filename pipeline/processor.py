"""Multi-threaded frame processing pipeline.

Coordinates detection, tracking, and alerting across multiple
camera streams with configurable processing stages.
"""

import threading
import time
import numpy as np
from typing import Dict, List, Optional
from queue import Queue, Empty
from core.base import FrameResult, Detection
from pipeline.stream_reader import StreamReader


class ProcessingStage:
    """Base class for a processing pipeline stage."""
    
    def __init__(self, name: str):
        self.name = name
    
    def process(self, frame: np.ndarray, detections: List[Detection], 
                context: dict) -> tuple:
        return frame, detections, context


class FrameProcessor:
    """Main processing pipeline for camera frames.
    
    Coordinates the flow: Read -> Detect -> Track -> Alert -> Record
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.detectors = {}
        self.trackers = {}
        self.stages: List[ProcessingStage] = []
        self.results: Dict[str, Queue] = {}
        self.is_running = False
        self._threads: Dict[str, threading.Thread] = {}
    
    def register_detector(self, camera_id: str, detector):
        """Register a detector for a camera."""
        self.detectors[camera_id] = detector
    
    def register_tracker(self, camera_id: str, tracker):
        """Register a tracker for a camera."""
        self.trackers[camera_id] = tracker
    
    def add_stage(self, stage: ProcessingStage):
        """Add a processing stage to the pipeline."""
        self.stages.append(stage)
    
    def process_frame(self, camera_id: str, frame: np.ndarray) -> FrameResult:
        """Process a single frame through the full pipeline."""
        start_time = time.perf_counter()
        
        # Detection
        detections = []
        detector = self.detectors.get(camera_id)
        if detector:
            detections = detector.detect(frame)
        
        # Tracking
        tracker = self.trackers.get(camera_id)
        if tracker:
            detections = tracker.update(detections)
        
        # Run through processing stages
        context = {"camera_id": camera_id}
        for stage in self.stages:
            frame, detections, context = stage.process(frame, detections, context)
        
        processing_time = (time.perf_counter() - start_time) * 1000
        
        return FrameResult(
            detections=detections,
            frame=frame,
            camera_id=camera_id,
            frame_id=0,
            timestamp=time.time(),
            processing_time_ms=processing_time,
        )
    
    def start_continuous(self, streams: Dict[str, StreamReader]):
        """Start continuous processing for multiple camera streams."""
        self.is_running = True
        for camera_id, reader in streams.items():
            self.results[camera_id] = Queue(maxsize=100)
            t = threading.Thread(
                target=self._process_loop,
                args=(camera_id, reader),
                daemon=True
            )
            self._threads[camera_id] = t
            t.start()
    
    def stop_continuous(self):
        self.is_running = False
        for t in self._threads.values():
            t.join(timeout=5.0)
    
    def get_latest_result(self, camera_id: str) -> Optional[FrameResult]:
        queue = self.results.get(camera_id)
        if queue and not queue.empty():
            try:
                return queue.get_nowait()
            except Empty:
                pass
        return None
    
    def _process_loop(self, camera_id: str, reader: StreamReader):
        while self.is_running:
            frame = reader.read()
            if frame is None:
                time.sleep(0.01)
                continue
            
            result = self.process_frame(camera_id, frame)
            
            queue = self.results.get(camera_id)
            if queue and not queue.full():
                queue.put(result)
