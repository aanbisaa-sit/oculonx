#!/usr/bin/env python3
"""Performance benchmarking for OculonX detection pipeline."""

import time
import numpy as np
import argparse
from detectors.yolo_detector import YOLODetector


def benchmark_detection(model_name: str = "yolov8n", num_frames: int = 100,
                       resolution: tuple = (1920, 1080)):
    print(f"Benchmarking {model_name} at {resolution[0]}x{resolution[1]}")
    print(f"Frames: {num_frames}")
    
    detector = YOLODetector({"model": model_name, "confidence_threshold": 0.5})
    detector.load_model()
    
    # Warmup
    dummy = np.random.randint(0, 255, (*resolution, 3), dtype=np.uint8)
    for _ in range(5):
        detector.detect(dummy)
    
    # Benchmark
    times = []
    for i in range(num_frames):
        frame = np.random.randint(0, 255, (*resolution, 3), dtype=np.uint8)
        start = time.perf_counter()
        detections = detector.detect(frame)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
        
        if (i + 1) % 20 == 0:
            print(f"  Frame {i+1}: {elapsed*1000:.1f}ms ({len(detections)} detections)")
    
    times = np.array(times)
    print(f"\nResults:")
    print(f"  Mean: {times.mean()*1000:.1f}ms")
    print(f"  Std:  {times.std()*1000:.1f}ms")
    print(f"  Min:  {times.min()*1000:.1f}ms")
    print(f"  Max:  {times.max()*1000:.1f}ms")
    print(f"  FPS:  {1/times.mean():.1f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="yolov8n")
    parser.add_argument("--frames", type=int, default=100)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()
    
    benchmark_detection(args.model, args.frames, (args.height, args.width))
