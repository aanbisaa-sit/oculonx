#!/bin/bash
# OculonX Setup Script
echo "Setting up OculonX..."
pip install -r requirements.txt
mkdir -p recordings snapshots logs models
echo "Setup complete. Run: python oculonx.py --config config/default.yaml"
