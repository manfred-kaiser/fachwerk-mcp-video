#!/bin/sh
# Rebuild the video: speech, timeline, frames, mp4 and gif. Run ./setup.sh once before.
# VOICE and SPEED can be set: SPEED=0.95 ./build.sh
set -eu
cd "$(dirname "$0")"

[ -x venv/bin/python ] || { echo "run ./setup.sh first" >&2; exit 1; }
[ -f models/kokoro-v1.0.onnx ] || { echo "model files missing, run ./setup.sh" >&2; exit 1; }

VOICE=${VOICE:-af_heart}
SPEED=${SPEED:-1.0}

venv/bin/python tts_segments.py "$VOICE" "$SPEED" audio
python3 -I build_scene.py
END=$(python3 -I -c "import json; print(json.load(open('timeline.json'))['end'])")
rm -rf frames
node render.mjs "$END" 24 frames
venv/bin/python make_video.py frames explainer
