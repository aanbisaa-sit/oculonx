# Changelog

All notable changes to OculonX are documented in this file.

## [1.0.0] - 2026-06-02

### Added
- Real-time object detection with YOLOv8 on AMD ROCm
- Multi-camera concurrent stream processing
- Motion-triggered recording with pre-event buffer
- Person re-identification tracker with IoU-based association
- Anomaly detection using autoencoder reconstruction error
- Zone-based intrusion detection with polygon zones
- License plate recognition for vehicle monitoring
- REST API for external system integration
- WebSocket support for real-time dashboard updates
- Web-based monitoring dashboard with dark theme
- Event timeline and history management
- Alert engine with email, Telegram, and webhook channels
- Heat map generation for traffic analysis
- Person counting with line-crossing detection
- S3-compatible cloud storage for recordings
- SQLite/PostgreSQL database for event persistence
- Docker and Docker Compose deployment support
- Comprehensive test suite
- Performance benchmarking tools
- Sample configurations for common scenarios

### Supported Hardware
- AMD MI300X (CDNA 3) - Recommended
- AMD MI250X (CDNA 2) - Fully supported
- AMD RX 7900 XTX (RDNA 3) - Supported
- AMD RX 7800 XT (RDNA 3) - Supported

### Known Issues
- Face detection DNN backend requires manual model download
- Plate recognition OCR accuracy limited without custom training
- Dashboard requires modern browser (Chrome 90+, Firefox 88+)
