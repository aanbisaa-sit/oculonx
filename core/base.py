"""Base detector interface for all OculonX detection modules."""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import numpy as np


class DetectionClass(Enum):
    PERSON = "person"
    VEHICLE = "vehicle"
    CAR = "car"
    TRUCK = "truck"
    BICYCLE = "bicycle"
    MOTORCYCLE = "motorcycle"
    ANIMAL = "animal"
    UNKNOWN = "unknown"


@dataclass
class Detection:
    """Single object detection result."""
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    confidence: float
    class_name: str
    class_id: int
    track_id: Optional[int] = None
    timestamp: float = field(default_factory=time.time)
    camera_id: str = ""
    frame_id: int = 0
    
    @property
    def center(self) -> Tuple[int, int]:
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)
    
    @property
    def area(self) -> int:
        x1, y1, x2, y2 = self.bbox
        return max(0, x2 - x1) * max(0, y2 - y1)
    
    @property
    def width(self) -> int:
        return max(0, self.bbox[2] - self.bbox[0])
    
    @property
    def height(self) -> int:
        return max(0, self.bbox[3] - self.bbox[1])


@dataclass
class FrameResult:
    """Result of processing a single frame."""
    detections: List[Detection]
    frame: np.ndarray
    camera_id: str
    frame_id: int
    timestamp: float
    processing_time_ms: float = 0.0
    
    @property
    def person_count(self) -> int:
        return sum(1 for d in self.detections if d.class_name == "person")
    
    @property
    def vehicle_count(self) -> int:
        return sum(1 for d in self.detections if d.class_name in 
                   ["car", "truck", "bicycle", "motorcycle", "vehicle"])


class BaseDetector(ABC):
    """Abstract base class for all detection modules."""
    
    def __init__(self, config: dict):
        self.config = config
        self.device = config.get("device", "cuda")
        self.model = None
        self._is_loaded = False
    
    @abstractmethod
    def load_model(self):
        """Load model weights and initialize the detector."""
        pass
    
    @abstractmethod
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Run detection on a single frame."""
        pass
    
    def detect_batch(self, frames: List[np.ndarray]) -> List[List[Detection]]:
        """Run detection on a batch of frames."""
        return [self.detect(frame) for frame in frames]
    
    def is_loaded(self) -> bool:
        return self._is_loaded
    
    def warmup(self, frame_size: Tuple[int, int] = (1920, 1080)):
        """Warm up the model with a dummy inference."""
        dummy = np.zeros((*frame_size, 3), dtype=np.uint8)
        self.detect(dummy)
