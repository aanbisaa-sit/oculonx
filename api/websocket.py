"""WebSocket handler for real-time dashboard updates."""

from flask_socketio import SocketIO, emit
import time
import json


class WebSocketHandler:
    """Handles real-time communication with dashboard clients.
    
    Pushes live detection results, alerts, and camera status
    to connected dashboard instances.
    """
    
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio
        self.connected_clients = 0
        self._setup_handlers()
    
    def _setup_handlers(self):
        @self.socketio.on("connect")
        def handle_connect():
            self.connected_clients += 1
            emit("connected", {"message": "Connected to OculonX"})
        
        @self.socketio.on("disconnect")
        def handle_disconnect():
            self.connected_clients -= 1
        
        @self.socketio.on("subscribe_camera")
        def handle_subscribe(data):
            camera_id = data.get("camera_id")
            emit("subscribed", {"camera_id": camera_id})
    
    def push_detection(self, camera_id: str, detections: list):
        """Push detection results to all connected clients."""
        self.socketio.emit("detections", {
            "camera_id": camera_id,
            "detections": detections,
            "timestamp": time.time(),
        })
    
    def push_alert(self, alert: dict):
        """Push alert to all connected clients."""
        self.socketio.emit("alert", alert)
    
    def push_camera_status(self, status: dict):
        """Push camera status update."""
        self.socketio.emit("camera_status", status)
    
    def push_event(self, event: dict):
        """Push new surveillance event."""
        self.socketio.emit("event", event)
