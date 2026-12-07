"""Render the narration segments with Kokoro (ONNX) and print their durations.

Usage: python tts_segments.py <voice> <speed> <out dir>
"""

import json
import sys
import wave
from pathlib import Path

import numpy as np
from kokoro_onnx import Kokoro

BASE = Path(__file__).parent
voice, speed, out = sys.argv[1], float(sys.argv[2]), Path(sys.argv[3])
out.mkdir(exist_ok=True)

SEGMENTS = {
    "s1": "A real agent mistake: a regex left old parentheses behind.",
    "s2": "The tests still passed.",
    "s3": "Now the gate refuses it before anything is written.",
}

kokoro = Kokoro(str(BASE / "models" / "kokoro-v1.0.onnx"), str(BASE / "models" / "voices-v1.0.bin"))
durations = {}
for name, text in SEGMENTS.items():
    samples, rate = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(out / f"{name}.wav"), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())
    durations[name] = round(len(samples) / rate, 3)
(out / "durations.json").write_text(json.dumps({"rate": rate, "durations": durations}))
print(durations, "total", round(sum(durations.values()), 2))
