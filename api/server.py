"""REST API server for OculonX surveillance platform.

Provides endpoints for camera management, event queries,
configuration, and system status.
"""

from flask import Flask, jsonify, request, Response
from flask_socketio import SocketIO
import time
import json


def create_app(config: dict, camera_manager=None, processor=None, 
               timeline=None, alert_engine=None) -> Flask:
    """Create the Flask application with all routes."""
    
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.get("server", {}).get("secret_key", "oculonx")
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # System status
    @app.route("/api/status")
    def get_status():
        cameras = camera_manager.get_all_status() if camera_manager else {}
        return jsonify({
            "status": "running",
            "uptime": time.time(),
            "cameras": cameras,
            "events": timeline.get_stats() if timeline else {},
        })
    
    # Camera endpoints
    @app.route("/api/cameras")
    def list_cameras():
        if not camera_manager:
            return jsonify({"cameras": []})
        return jsonify({"cameras": camera_manager.get_all_status()})
    
    @app.route("/api/cameras/<camera_id>/snapshot")
    def get_snapshot(camera_id):
        if not camera_manager:
            return jsonify({"error": "No camera manager"}), 404
        
        stream = camera_manager.get_stream(camera_id)
        if not stream:
            return jsonify({"error": "Camera not found"}), 404
        
        frame = stream.read()
        if frame is None:
            return jsonify({"error": "No frame available"}), 503
        
        import cv2
        _, buffer = cv2.imencode(".jpg", frame)
        return Response(buffer.tobytes(), mimetype="image/jpeg")
    
    # Event endpoints
    @app.route("/api/events")
    def list_events():
        if not timeline:
            return jsonify({"events": []})
        count = request.args.get("count", 50, type=int)
        severity = request.args.get("severity")
        events = timeline.get_recent(count=count, severity=severity)
        return jsonify({
            "events": [{
                "id": e.event_id,
                "type": e.event_type,
                "camera": e.camera_id,
                "timestamp": e.timestamp,
                "description": e.description,
                "severity": e.severity,
            } for e in events]
        })
    
    # Alert endpoints
    @app.route("/api/alerts")
    def list_alerts():
        if not alert_engine:
            return jsonify({"alerts": []})
        return jsonify({"alerts": alert_engine.get_recent_alerts()})
    
    # Detection endpoints
    @app.route("/api/detect/<camera_id>")
    def get_detections(camera_id):
        if not processor:
            return jsonify({"error": "No processor"}), 500
        
        result = processor.get_latest_result(camera_id)
        if not result:
            return jsonify({"error": "No result available"}), 404
        
        return jsonify({
            "camera_id": result.camera_id,
            "detections": [{
                "bbox": d.bbox,
                "confidence": d.confidence,
                "class": d.class_name,
                "track_id": d.track_id,
            } for d in result.detections],
            "processing_time_ms": result.processing_time_ms,
        })
    
    # Configuration
    @app.route("/api/config", methods=["GET"])
    def get_config():
        safe_config = {k: v for k, v in config.items() if k != "alerts"}
        return jsonify(safe_config)
    
    @app.route("/api/health")
    def health_check():
        return jsonify({"status": "healthy", "timestamp": time.time()})
    
    return app, socketio
