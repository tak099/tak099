#!/usr/bin/env bash
# One-time setup for the Shorts builder. Safe to run again.
# Needs: Python 3, Node with Playwright and Chromium, ffmpeg.
set -euo pipefail
cd "$(dirname "$0")/engine"

pip install -q kokoro-onnx soundfile numpy

mkdir -p models
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s models/kokoro.onnx ] || curl -sL -o models/kokoro.onnx "$BASE/kokoro-v1.0.int8.onnx"
[ -s models/voices.bin ]  || curl -sL -o models/voices.bin  "$BASE/voices-v1.0.bin"

command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: apt-get install -y ffmpeg"; exit 1; }
node -e "require('playwright')" 2>/dev/null || echo "Playwright not found: npm install playwright && npx playwright install chromium"
echo "Setup complete."
