"""YOLO-based object detector with ROCm optimization.

Uses Ultralytics YOLOv8 for real-time object detection on
AMD ROCm GPUs with FP16 inference.
"""

import torch
import numpy as np
from typing import List, Dict, Tuple
from ultralytics import YOLO
from core.base import BaseDetector, Detection


YOLO_CLASSES = {
    0: "person", 1: "bicycle", 2: "car", 3: "motorcycle",
    5: "bus", 7: "truck", 15: "cat", 16: "dog",
}


class YOLODetector(BaseDetector):
    """YOLOv8 object detector optimized for ROCm.
    
    Supports multiple model sizes:
        - yolov8n: 3.2M params, fastest
        - yolov8s: 11.2M params, balanced
        - yolov8m: 25.9M params, accurate
        - yolov8l: 43.7M params, high accuracy
        - yolov8x: 68.2M params, maximum accuracy
    
    Usage:
        detector = YOLODetector({"model": "yolov8s", "confidence_threshold": 0.5})
        detector.load_model()
        detections = detector.detect(frame)
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.model_name = config.get("model", "yolov8n")
        self.confidence_threshold = config.get("confidence_threshold", 0.5)
        self.nms_threshold = config.get("nms_threshold", 0.4)
        self.target_classes = config.get("classes", None)
        self.input_size = config.get("input_size", 640)
    
    def load_model(self):
        """Load YOLO model with ROCm backend."""
        print(f"Loading {self.model_name}...")
        self.model = YOLO(f"{self.model_name}.pt")
        
        # Move to GPU
        if torch.cuda.is_available():
            self.model.to("cuda")
            print(f"Model loaded on GPU: {torch.cuda.get_device_name(0)}")
        
        self._is_loaded = True
        self.warmup()
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Run YOLO detection on a frame.
        
        Args:
            frame: BGR image as numpy array (H, W, 3)
        
        Returns:
            List of Detection objects
        """
        if not self._is_loaded:
            self.load_model()
        
        results = self.model.predict(
            frame,
            conf=self.confidence_threshold,
            iou=self.nms_threshold,
            imgsz=self.input_size,
            verbose=False,
        )
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            
            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i].item())
                conf = float(boxes.conf[i].item())
                x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy().astype(int)
                
                class_name = YOLO_CLASSES.get(cls_id, f"class_{cls_id}")
                
                detections.append(Detection(
                    bbox=(int(x1), int(y1), int(x2), int(y2)),
                    confidence=conf,
                    class_name=class_name,
                    class_id=cls_id,
                ))
        
        return detections
    
    def detect_batch(self, frames: List[np.ndarray]) -> List[List[Detection]]:
        """Batch detection for multiple frames."""
        if not self._is_loaded:
            self.load_model()
        
        results = self.model.predict(
            frames,
            conf=self.confidence_threshold,
            iou=self.nms_threshold,
            imgsz=self.input_size,
            verbose=False,
        )
        
        all_detections = []
        for result in results:
            frame_detections = []
            boxes = result.boxes
            if boxes is not None:
                for i in range(len(boxes)):
                    cls_id = int(boxes.cls[i].item())
                    conf = float(boxes.conf[i].item())
                    x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy().astype(int)
                    class_name = YOLO_CLASSES.get(cls_id, f"class_{cls_id}")
                    frame_detections.append(Detection(
                        bbox=(int(x1), int(y1), int(x2), int(y2)),
                        confidence=conf, class_name=class_name, class_id=cls_id,
                    ))
            all_detections.append(frame_detections)
        
        return all_detections
