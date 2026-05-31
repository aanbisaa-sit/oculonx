"""Heat map generator for zone occupancy analysis.

Generates visual heat maps showing where objects spend the most
time across camera views, useful for traffic analysis and zone planning.
"""

import numpy as np
from typing import List, Tuple
from collections import defaultdict
import time


class HeatmapGenerator:
    """Generates and maintains heat maps from detection data.
    
    Accumulates object positions over time and produces
    color-coded heat maps for visualization.
    """
    
    def __init__(self, resolution: Tuple[int, int] = (100, 100), 
                 decay_factor: float = 0.99):
        self.resolution = resolution
        self.decay_factor = decay_factor
        self.heatmaps: dict = {}  # camera_id -> heatmap array
        self.total_points: dict = defaultdict(int)
    
    def update(self, camera_id: str, detections: list, frame_shape: tuple):
        """Update heat map with new detection positions."""
        if camera_id not in self.heatmaps:
            self.heatmaps[camera_id] = np.zeros(self.resolution, dtype=np.float32)
        
        heatmap = self.heatmaps[camera_id]
        h, w = frame_shape[:2]
        
        # Apply decay
        heatmap *= self.decay_factor
        
        # Add new detections
        for det in detections:
            cx, cy = det.center
            grid_x = int(cx / w * self.resolution[0])
            grid_y = int(cy / h * self.resolution[1])
            
            grid_x = max(0, min(grid_x, self.resolution[0] - 1))
            grid_y = max(0, min(grid_y, self.resolution[1] - 1))
            
            # Gaussian splat
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    gx, gy = grid_x + dx, grid_y + dy
                    if 0 <= gx < self.resolution[0] and 0 <= gy < self.resolution[1]:
                        dist = (dx**2 + dy**2) ** 0.5
                        heatmap[gx, gy] += np.exp(-dist / 2)
            
            self.total_points[camera_id] += 1
    
    def get_heatmap(self, camera_id: str) -> np.ndarray:
        """Get current heat map for a camera."""
        if camera_id not in self.heatmaps:
            return np.zeros(self.resolution, dtype=np.float32)
        return self.heatmaps[camera_id].copy()
    
    def get_normalized(self, camera_id: str) -> np.ndarray:
        """Get normalized heat map (0-1 range)."""
        heatmap = self.get_heatmap(camera_id)
        max_val = heatmap.max()
        if max_val > 0:
            heatmap = heatmap / max_val
        return heatmap
    
    def get_hotspots(self, camera_id: str, threshold: float = 0.7) -> List[Tuple[int, int]]:
        """Find hotspot locations above threshold."""
        heatmap = self.get_normalized(camera_id)
        hotspots = np.argwhere(heatmap > threshold)
        return [(int(x), int(y)) for x, y in hotspots]
    
    def reset(self, camera_id: str = None):
        """Reset heat map data."""
        if camera_id:
            self.heatmaps.pop(camera_id, None)
        else:
            self.heatmaps.clear()
