# OculonX

Ocular computing for CCTV systems on AMD accelerators.

An open-source, GPU-accelerated video surveillance analytics platform built with Python and AMD ROCm. OculonX transforms raw CCTV footage into actionable intelligence through real-time object detection, anomaly recognition, and behavioral analytics.

## Why OculonX?

Traditional CCTV monitoring relies on human operators staring at dozens of screens. OculonX replaces reactive watching with proactive intelligence. It detects threats as they unfold, tracks subjects across camera networks, and surfaces only the events that matter.

Built from the ground up for AMD hardware, OculonX leverages ROCm to deliver inference speeds that make real-time analysis of dozens of simultaneous camera feeds practical on a single workstation.

## Features

- Real-time object detection (persons, vehicles, objects) via YOLO on ROCm
- Multi-camera stream processing with concurrent pipeline management
- Motion-triggered recording to eliminate hours of empty footage
- Person re-identification across non-overlapping camera views
- Anomaly detection using unsupervised learning on motion patterns
- Zone-based intrusion detection with configurable alert boundaries
- License plate recognition for vehicle access control
- Live web dashboard with multi-camera grid view
- REST API and WebSocket integration for third-party systems
- Alert dispatch via email, Telegram, and webhooks

## Quick Start

```bash
git clone https://github.com/aanbisaa-sit/oculonx.git
cd oculonx
pip install -r requirements.txt
python oculonx.py --config configs/default.yaml
```

Open http://localhost:8080 in your browser to access the dashboard.

## Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | AMD RX 7900 XTX | AMD MI300X / MI250X |
| CPU | 8-core x86_64 | 16+ core EPYC |
| RAM | 16 GB | 64 GB |
| Storage | 100 GB SSD | 1 TB NVMe |
| Network | 1 Gbps | 10 Gbps |

## License

MIT License. See [LICENSE](LICENSE) for details.
