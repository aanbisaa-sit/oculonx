"""Face detection module using Haar cascades and DNN-based detector."""

import cv2
import numpy as np
from typing import List
from core.base import BaseDetector, Detection


class FaceDetector(BaseDetector):
    """Face detector supporting Haar cascade and DNN backends.
    
    DNN backend provides better accuracy for varied angles and
    lighting conditions common in surveillance footage.
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.backend = config.get("backend", "dnn")
        self.confidence_threshold = config.get("confidence_threshold", 0.7)
        self.nms_threshold = config.get("nms_threshold", 0.4)
        self.net = None
    
    def load_model(self):
        """Load face detection model."""
        if self.backend == "dnn":
            self.net = cv2.dnn.readNetFromCaffe(
                "models/deploy.prototxt",
                "models/res10_300x300_ssd_iter_140000.caffemodel"
            )
            if cv2.cuda.getCudaEnabledDeviceCount() > 0:
                self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
                self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
        else:
            self.cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            )
        
        self._is_loaded = True
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Detect faces in a frame."""
        if not self._is_loaded:
            self.load_model()
        
        if self.backend == "dnn":
            return self._detect_dnn(frame)
        return self._detect_haar(frame)
    
    def _detect_dnn(self, frame: np.ndarray) -> List[Detection]:
        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(
            cv2.resize(frame, (300, 300)), 1.0, (300, 300), (104.0, 177.0, 123.0)
        )
        self.net.setInput(blob)
        detections_raw = self.net.forward()
        
        detections = []
        for i in range(detections_raw.shape[2]):
            confidence = detections_raw[0, 0, i, 2]
            if confidence < self.confidence_threshold:
                continue
            
            box = detections_raw[0, 0, i, 3:7] * np.array([w, h, w, h])
            x1, y1, x2, y2 = box.astype(int)
            
            detections.append(Detection(
                bbox=(max(0, x1), max(0, y1), min(w, x2), min(h, y2)),
                confidence=float(confidence),
                class_name="face",
                class_id=-2,
            ))
        
        return detections
    
    def _detect_haar(self, frame: np.ndarray) -> List[Detection]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
        
        detections = []
        for (x, y, w, h) in faces:
            detections.append(Detection(
                bbox=(x, y, x + w, y + h),
                confidence=0.85,
                class_name="face",
                class_id=-2,
            ))
        
        return detections
