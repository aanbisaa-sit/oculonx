# OculonX - Surveillance Analytics Platform
# AMD ROCm GPU-accelerated Docker image

FROM rocm/pytorch:rocm6.0_ubuntu22.04_py3.10_pytorch_2.1

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# System dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application
COPY . .

# Create directories
RUN mkdir -p recordings snapshots logs models

# Expose ports
EXPOSE 8080 5000

# Health check
HEALTHCHECK --interval=30s --timeout=5s \
    CMD curl -f http://localhost:8080/api/health || exit 1

ENTRYPOINT ["python"]
CMD ["oculonx.py", "--config", "config/default.yaml"]
