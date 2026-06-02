# Deployment Guide

## Quick Start (Local)

```bash
# Clone and install
git clone https://github.com/aanbisaa-sit/oculonx.git
cd oculonx
pip install -r requirements.txt

# Run with default config
python oculonx.py --config config/default.yaml
```

## Docker Deployment

```bash
# Build image
docker build -t oculonx -f docker/Dockerfile .

# Run with GPU access
docker run --device=/dev/kfd --device=/dev/dri \
  -p 8080:8080 \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/recordings:/app/recordings \
  oculonx
```

## Multi-Camera Setup

For deployments with 4+ cameras, use Docker Compose:

```bash
docker compose -f docker/docker-compose.yaml up
```

## Production Checklist

- [ ] Change `secret_key` in configuration
- [ ] Set up TLS/SSL termination (nginx/caddy)
- [ ] Configure firewall rules (allow 8080)
- [ ] Set up log rotation
- [ ] Configure backup for recordings
- [ ] Test alert channels (email, Telegram)
- [ ] Verify GPU detection with `rocm-smi`
- [ ] Set `debug: false` in production config

## System Requirements

### Minimum (1-2 cameras)
- AMD GPU with 8GB+ VRAM
- 16GB RAM
- 4-core CPU
- 100GB SSD

### Recommended (4-8 cameras)
- AMD MI300X or MI250X
- 64GB RAM
- 16-core EPYC CPU
- 1TB NVMe SSD
- 10Gbps network

## Monitoring

Health check endpoint: `GET /api/health`

```json
{
  "status": "healthy",
  "timestamp": 1717200000.0
}
```
