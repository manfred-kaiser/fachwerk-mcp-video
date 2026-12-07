"""Render the narration segments with Kokoro (ONNX) and write their durations.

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

# Spoken forms are written out where the written form would be read badly ("M C P", "u v x").
SEGMENTS = {
    # what it is and what it brings
    "a1": "fachwerk M C P gives your coding agent an index of your Python project.",
    "a2": "Callers: two or three turns instead of five or six.",
    "a3": "A rename over three files: four or five instead of twelve to eighteen.",
    "a4": "Python only, and still in beta.",
    # the write gate, with the real mistake
    "b1": "Every change is checked before it is written.",
    "b2": "This mistake was made by a real LLM, in a real session.",
    "b2b": "A regex left old parentheses behind.",
    "b3": "The tests still passed.",
    "b4": "Now the gate refuses it.",
    "b5": "Escape the parentheses, and it goes through.",
    # end card
    "z": "To try it: u v x, fachwerk M C P, init.",
}

kokoro = Kokoro(str(BASE / "models" / "kokoro-v1.0.onnx"), str(BASE / "models" / "voices-v1.0.bin"))
durations = {}
rate = 24000
for name, text in SEGMENTS.items():
    samples, rate = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(out / f"{name}.wav"), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())
    durations[name] = round(len(samples) / rate, 3)
(out / "durations.json").write_text(
    json.dumps({"voice": voice, "speed": speed, "rate": rate, "texts": SEGMENTS, "durations": durations}, indent=2)
)
print(durations)
print("speech total:", round(sum(durations.values()), 2), "s")
