"""Render one sample line with Kokoro (ONNX) and report its duration."""

import sys
import wave
from pathlib import Path

import numpy as np
from kokoro_onnx import Kokoro

BASE = Path(__file__).parent
voice = sys.argv[1]
text = sys.argv[2]
out = Path(sys.argv[3])

kokoro = Kokoro(str(BASE / "models" / "kokoro-v1.0.onnx"), str(BASE / "models" / "voices-v1.0.bin"))
samples, rate = kokoro.create(text, voice=voice, speed=1.0, lang="en-us")
pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
with wave.open(str(out), "wb") as handle:
    handle.setnchannels(1)
    handle.setsampwidth(2)
    handle.setframerate(rate)
    handle.writeframes(pcm.tobytes())
print(f"{voice}: {len(samples) / rate:.2f} s at {rate} Hz, peak {float(np.abs(samples).max()):.2f}")
