# API Reference

## Base URL

```
http://localhost:8080/api
```

## Endpoints

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/status` | System status with camera info |
| GET | `/config` | Current configuration (safe) |

### Cameras

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/cameras` | List all cameras and status |
| GET | `/cameras/:id/snapshot` | Get current frame as JPEG |
| GET | `/detect/:id` | Get latest detections for camera |

### Events

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/events` | List recent events |
| GET | `/events?severity=critical` | Filter by severity |
| GET | `/events?camera_id=cam_01` | Filter by camera |

### Alerts

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/alerts` | List recent alerts |

## WebSocket Events

Connect to `ws://localhost:8080/socket.io/`

### Client Events
- `subscribe_camera` - Subscribe to camera updates

### Server Events
- `detections` - Real-time detection results
- `alert` - New alert triggered
- `camera_status` - Camera status change
- `event` - New surveillance event

## Example: Get Detections

```bash
curl http://localhost:8080/api/detect/cam_01
```

Response:
```json
{
  "camera_id": "cam_01",
  "detections": [
    {
      "bbox": [100, 150, 250, 400],
      "confidence": 0.92,
      "class": "person",
      "track_id": 1
    }
  ],
  "processing_time_ms": 23.5
}
```

## Example: Stream Snapshot

```bash
curl http://localhost:8080/api/cameras/cam_01/snapshot -o frame.jpg
```
