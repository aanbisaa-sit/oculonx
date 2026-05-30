"""Multi-camera manager for concurrent stream management."""

import threading
from typing import Dict, List, Optional
from pipeline.stream_reader import StreamReader


class CameraManager:
    """Manages multiple camera streams concurrently.
    
    Handles stream lifecycle, health monitoring, and provides
    a unified interface for accessing camera feeds.
    """
    
    def __init__(self, config: dict):
        self.cameras_config = config.get("cameras", [])
        self.streams: Dict[str, StreamReader] = {}
        self.health_status: Dict[str, dict] = {}
    
    def initialize(self):
        """Initialize all configured camera streams."""
        for cam_cfg in self.cameras_config:
            cam_id = cam_cfg["id"]
            url = cam_cfg["url"]
            fps = cam_cfg.get("fps", 15)
            
            reader = StreamReader(url, buffer_size=fps * 3)
            self.streams[cam_id] = reader
            self.health_status[cam_id] = {"status": "initialized"}
            
            print(f"Camera initialized: {cam_cfg.get('name', cam_id)} ({url})")
    
    def start_all(self):
        """Start all camera streams."""
        for cam_id, reader in self.streams.items():
            reader.start()
            self.health_status[cam_id]["status"] = "starting"
    
    def stop_all(self):
        """Stop all camera streams."""
        for cam_id, reader in self.streams.items():
            reader.stop()
            self.health_status[cam_id]["status"] = "stopped"
    
    def get_stream(self, camera_id: str) -> Optional[StreamReader]:
        return self.streams.get(camera_id)
    
    def get_all_status(self) -> Dict[str, dict]:
        for cam_id, reader in self.streams.items():
            status = reader.get_status()
            status["config_name"] = next(
                (c.get("name", cam_id) for c in self.cameras_config if c["id"] == cam_id),
                cam_id
            )
            self.health_status[cam_id] = status
        return self.health_status
    
    def get_active_cameras(self) -> List[str]:
        return [cid for cid, r in self.streams.items() if r.is_connected]
