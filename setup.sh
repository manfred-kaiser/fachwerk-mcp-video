#!/bin/sh
# One time setup: venv with kokoro-onnx and imageio-ffmpeg, the Kokoro model files (about 350 MB), sha256 check.
# Chromium and Node 22 or newer must be installed already.
set -eu
cd "$(dirname "$0")"

for tool in chromium node python3; do
  command -v "$tool" >/dev/null || { echo "missing: $tool" >&2; exit 1; }
done

[ -d venv ] || python3 -m venv venv
venv/bin/pip install --quiet kokoro-onnx imageio-ffmpeg

mkdir -p models
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for file in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -f "models/$file" ] || curl -L --fail -o "models/$file" "$BASE/$file"
done
sha256sum -c models.sha256
echo "setup done"
