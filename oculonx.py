#!/usr/bin/env python3
"""OculonX - Occlusion-aware surveillance analytics on AMD ROCm.

Main entry point for the OculonX surveillance platform.

Usage:
    python oculonx.py --config configs/default.yaml
    python oculonx.py --config configs/multi_camera.yaml --port 8080
"""

import argparse
import yaml
import sys
import signal
import time
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(description="OculonX Surveillance Platform")
    parser.add_argument("--config", "-c", default="config/default.yaml",
                       help="Configuration file path")
    parser.add_argument("--port", type=int, default=None,
                       help="Override server port")
    parser.add_argument("--host", default=None,
                       help="Override server host")
    parser.add_argument("--debug", action="store_true",
                       help="Enable debug mode")
    return parser.parse_args()


def load_config(config_path: str) -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def main():
    args = parse_args()
    config = load_config(args.config)
    
    if args.port:
        config.setdefault("server", {})["port"] = args.port
    if args.host:
        config.setdefault("server", {})["host"] = args.host
    if args.debug:
        config.setdefault("server", {})["debug"] = True
    
    print("=" * 50)
    print("  OculonX - Surveillance Analytics Platform")
    print("  Powered by AMD ROCm GPU Acceleration")
    print("=" * 50)
    
    # Initialize components
    from pipeline.camera_manager import CameraManager
    from pipeline.processor import FrameProcessor
    from pipeline.recorder import EventRecorder
    from pipeline.scheduler import EventTimeline
    from pipeline.zones import ZoneManager
    from detectors.yolo_detector import YOLODetector
    from detectors.tracker import PersonTracker
    from detectors.anomaly_detector import AnomalyDetector
    from alerts.engine import AlertEngine
    from storage.database import Database
    from api.server import create_app
    
    # Camera manager
    camera_mgr = CameraManager(config)
    camera_mgr.initialize()
    
    # Detection
    detector_config = config.get("detection", {})
    detector_config["device"] = config.get("hardware", {}).get("device", "cuda")
    detector = YOLODetector(detector_config)
    detector.load_model()
    
    # Processing pipeline
    processor = FrameProcessor(config)
    for cam_id in camera_mgr.streams:
        processor.register_detector(cam_id, detector)
        processor.register_tracker(cam_id, PersonTracker({}))
    
    # Timeline and alerts
    timeline = EventTimeline()
    alert_engine = AlertEngine(config.get("alerts", {}))
    
    # Recording
    recorder = EventRecorder(config.get("recording", {}))
    
    # Database
    db = Database()
    
    # Zones
    zones = ZoneManager.from_config(config.get("cameras", []))
    
    # API server
    app, socketio = create_app(config, camera_mgr, processor, timeline, alert_engine)
    
    # Start cameras
    camera_mgr.start_all()
    processor.start_continuous(camera_mgr.streams)
    
    host = config.get("server", {}).get("host", "0.0.0.0")
    port = config.get("server", {}).get("port", 8080)
    
    print(f"\nDashboard: http://localhost:{port}")
    print(f"Cameras: {len(camera_mgr.streams)}")
    print(f"Model: {detector_config.get('model', 'yolov8n')}")
    print(f"Device: {detector_config.get('device', 'cuda')}")
    print("\nPress Ctrl+C to stop\n")
    
    try:
        socketio.run(app, host=host, port=port, debug=config.get("server", {}).get("debug", False))
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        processor.stop_continuous()
        camera_mgr.stop_all()
        recorder.stop()
        print("OculonX stopped.")


if __name__ == "__main__":
    main()
