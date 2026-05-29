"""Anomaly detection engine using autoencoders.

Learns normal motion patterns from surveillance footage and
flags unusual activities that deviate from the learned baseline.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import List, Dict, Tuple
from collections import deque
import time


class AnomalyAutoencoder(nn.Module):
    """Convolutional autoencoder for anomaly detection.
    
    Trained on normal surveillance patterns. High reconstruction
    error indicates anomalous behavior.
    """
    
    def __init__(self, input_dim: int = 64, latent_dim: int = 32):
        super().__init__()
        
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, latent_dim),
        )
        
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Linear(128, input_dim),
            nn.Sigmoid(),
        )
    
    def forward(self, x):
        latent = self.encoder(x)
        reconstructed = self.decoder(latent)
        return reconstructed, latent


class AnomalyDetector:
    """Detects anomalous behavior in surveillance streams.
    
    Uses a sliding window of motion features to identify events
    that deviate from learned normal patterns.
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.window_size = config.get("window_size", 30)
        self.threshold = config.get("anomaly_threshold", 0.15)
        self.feature_dim = config.get("feature_dim", 64)
        self.model = None
        self.feature_buffer = deque(maxlen=self.window_size)
        self.anomaly_history = deque(maxlen=1000)
        self.is_trained = False
    
    def load_model(self, checkpoint_path: str = None):
        """Load or initialize the anomaly detection model."""
        self.model = AnomalyAutoencoder(input_dim=self.feature_dim)
        
        if checkpoint_path:
            state_dict = torch.load(checkpoint_path, map_location="cpu")
            self.model.load_state_dict(state_dict)
            self.is_trained = True
        
        if torch.cuda.is_available():
            self.model = self.model.cuda()
        self.model.eval()
    
    def extract_features(self, detections: list, frame_shape: tuple) -> np.ndarray:
        """Extract motion features from detections."""
        h, w = frame_shape[:2]
        features = np.zeros(self.feature_dim, dtype=np.float32)
        
        for i, det in enumerate(detections[:16]):
            idx = i * 4
            if idx + 3 < self.feature_dim:
                x1, y1, x2, y2 = det.bbox
                features[idx] = x1 / w
                features[idx + 1] = y1 / h
                features[idx + 2] = (x2 - x1) / w
                features[idx + 3] = (y2 - y1) / h
        
        return features
    
    def detect(self, detections: list, frame_shape: tuple) -> Dict:
        """Run anomaly detection on current frame detections.
        
        Returns anomaly score and whether an alert should be raised.
        """
        features = self.extract_features(detections, frame_shape)
        self.feature_buffer.append(features)
        
        if len(self.feature_buffer) < self.window_size:
            return {"score": 0.0, "is_anomaly": False, "confidence": 0.0}
        
        if not self.is_trained:
            return self._statistical_detection()
        
        return self._model_detection()
    
    def _statistical_detection(self) -> Dict:
        """Simple statistical anomaly detection."""
        recent = np.array(list(self.feature_buffer))
        mean = np.mean(recent, axis=0)
        std = np.std(recent, axis=0) + 1e-6
        
        current = recent[-1]
        z_scores = np.abs((current - mean) / std)
        score = float(np.mean(z_scores))
        
        is_anomaly = score > self.threshold * 3
        
        return {"score": score, "is_anomaly": is_anomaly, "confidence": min(score / 3, 1.0)}
    
    def _model_detection(self) -> Dict:
        """Autoencoder-based anomaly detection."""
        features = np.array(list(self.feature_buffer))
        input_tensor = torch.FloatTensor(features).unsqueeze(0)
        
        if torch.cuda.is_available():
            input_tensor = input_tensor.cuda()
        
        with torch.no_grad():
            reconstructed, latent = self.model(input_tensor)
        
        error = torch.mean((input_tensor - reconstructed) ** 2).item()
        is_anomaly = error > self.threshold
        
        return {"score": error, "is_anomaly": is_anomaly, "confidence": min(error / self.threshold, 1.0)}
