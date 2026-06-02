# OculonX

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![ROCm](https://img.shields.io/badge/ROCm-6.0+-red.svg)
![Status](https://img.shields.io/badge/status-v1.0.0-green.svg)

Ocular computing for CCTV systems on AMD accelerators.

An open-source, GPU-accelerated video surveillance analytics platform built with Python and AMD ROCm. OculonX transforms raw CCTV footage into actionable intelligence through real-time object detection, anomaly recognition, and behavioral analytics.

## Why OculonX?

Traditional CCTV monitoring relies on human operators staring at dozens of screens. OculonX replaces reactive watching with proactive intelligence. It detects threats as they unfold, tracks subjects across camera networks, and surfaces only the events that matter.

Built from the ground up for AMD hardware, OculonX leverages ROCm to deliver inference speeds that make real-time analysis of dozens of simultaneous camera feeds practical on a single workstation.

## Features

- **Real-time Detection**: YOLOv8-powered object detection for persons, vehicles, and objects
- **Multi-Camera**: Concurrent processing of 8+ camera streams on a single GPU
- **Smart Recording**: Motion-triggered recording saves 90% storage vs continuous recording
- **Person Tracking**: Consistent ID assignment across frames and camera views
- **Anomaly Detection**: Unsupervised learning identifies unusual patterns automatically
- **Zone Alerts**: Define polygon zones and get notified on intrusions
- **Plate Recognition**: Automatic license plate detection for vehicle access
- **Web Dashboard**: Live multi-camera grid view with real-time event feed
- **REST API**: Full API for integration with existing security systems
- **Alerts**: Email, Telegram, and webhook notifications with cooldown management

## Quick Start

```bash
git clone https://github.com/aanbisaa-sit/oculonx.git
cd oculonx
pip install -r requirements.txt
python oculonx.py --config config/default.yaml
```

Open http://localhost:8080 to access the dashboard.

## Docker

```bash
docker build -t oculonx -f docker/Dockerfile .
docker run --device=/dev/kfd --device=/dev/dri -p 8080:8080 oculonx
```

## Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | AMD RX 7900 XTX | AMD MI300X / MI250X |
| CPU | 8-core x86_64 | 16+ core EPYC |
| RAM | 16 GB | 64 GB |
| Storage | 100 GB SSD | 1 TB NVMe |
| Network | 1 Gbps | 10 Gbps |

## Documentation

- [Deployment Guide](docs/deployment.md)
- [API Reference](docs/api.md)
- [Security Checklist](docs/security.md)
- [Configuration Examples](config/)

## License

MIT License. See [LICENSE](LICENSE) for details.

---

**OculonX** — See everything. Miss nothing.
