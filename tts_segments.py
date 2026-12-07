"""Render the narration segments with Kokoro (ONNX) and write their durations.

Usage: python tts_segments.py <voice> <speed> <out dir>

The sentences about numbers are built from numbers.json, so a new table changes the speech, the bars and the
captions together. The English voice reads "fachwerk" as "fatch-work": the marker {fachwerk} in a sentence is
replaced by the phonemes below (German "ch" as in "Bach", English r); the rest of the sentence is converted as usual.
"""

import json
import sys
import wave
from pathlib import Path

import numpy as np
from kokoro_onnx import Kokoro
from kokoro_onnx.tokenizer import Tokenizer

BASE = Path(__file__).parent
voice, speed, out = sys.argv[1], float(sys.argv[2]), Path(sys.argv[3])
out.mkdir(exist_ok=True)

MARKER = "{fachwerk}"
NAME_PHONEMES = "fˈaxvɛɹk"

NUMBERS = json.loads((BASE / "numbers.json").read_text())

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(value: float) -> str:
    """Return a number rounded to a whole number, in words (0 to 99)."""
    number = int(round(value))
    if not 0 <= number <= 99:
        msg = f"number out of range for the speech: {value}"
        raise ValueError(msg)
    if number < 20:
        return ONES[number]
    tens, ones = divmod(number, 10)
    return TENS[tens] + (f"-{ONES[ones]}" if ones else "")


def down(pair: list[float]) -> str:
    """Return "X down to Y" for a pair [own, with]; a pair that does not go down needs a human to write the sentence."""
    own, with_tool = pair
    if not with_tool < own:
        msg = f"the value with the tool is not lower than without: {pair}; rewrite the sentence in tts_segments.py"
        raise ValueError(msg)
    return f"{words(own)} down to {words(with_tool)}"


def lower_everywhere(pairs: dict[str, list[float]]) -> None:
    """Refuse to say "lower in all three" when it is not true."""
    for task, (own, with_tool) in pairs.items():
        if not with_tool < own:
            msg = f"cost with the tool is not lower for {task}; rewrite the sentence in tts_segments.py"
            raise ValueError(msg)


lower_everywhere(NUMBERS["cost_usd"])
turns = NUMBERS["turns"]
NUMBER_WORDS = {3: "three", 4: "four", 5: "five"}

# Spoken forms are written out where the written form would be read badly ("M C P", "u v x").
SEGMENTS = {
    # what it is
    "a1": "{fachwerk} M C P gives your coding agent an index of your Python project.",
    "a1b": "Here on S S H M I T M, an open-source Python project. Who calls this function? One lookup, four callers.",
    # what it brings
    "a2": "We count turns, one round trip to the model, on the same project.",
    "a2c": f"Callers: {down(turns['callers'])}.",
    "a2r": f"A rename: {down(turns['rename'])}.",
    "a2s": f"A signature change: {down(turns['signature'])}.",
    "a2b": f"A real bug, shown by an integration test: {down(turns['bug'])}.",
    "a3": f"The estimated API cost per task is lower in all {NUMBER_WORDS[len(NUMBERS['cost_usd'])]}.",
    "m1": "Measured with Sonnet in Claude Code on S S H M I T M, five to eight runs per task, every run solved.",
    # the write gate, with the real mistake
    "b1": "The same server checks every change made through its tools before it is written.",
    "b2": "This mistake was made by a real LLM, in a real session.",
    "b2b": "A regex left old parentheses behind.",
    "b3": "The tests still passed.",
    "b4": "Now the gate refuses it.",
    "b5": "Escape the parentheses, and it goes through.",
    # what it touches
    "c1": "It writes only Python files, runs locally, and writes a change over several files all or nothing.",
    # end card
    "z": "To try it: u v x, {fachwerk} M C P, init.",
}

# The captions repeat the sentences, written the way the names are written.
CAPTION_OVERRIDES = {"z": "To try it: uvx fachwerk-mcp init."}
CAPTIONS = {
    name: CAPTION_OVERRIDES.get(name, text.replace("{fachwerk} M C P", "fachwerk-mcp").replace("S S H M I T M", "ssh-mitm"))
    for name, text in SEGMENTS.items()
}

kokoro = Kokoro(str(BASE / "models" / "kokoro-v1.0.onnx"), str(BASE / "models" / "voices-v1.0.bin"))
tokenizer = Tokenizer()


def phonemes(text: str) -> str:
    """Return the phonemes of a sentence, with the name spoken as NAME_PHONEMES."""
    parts = [part.strip() for part in text.split(MARKER)]
    converted = [tokenizer.phonemize(part, "en-us") if part else "" for part in parts]
    return f" {NAME_PHONEMES} ".join(converted).strip()


durations = {}
spoken = {}
rate = 24000
for name, text in SEGMENTS.items():
    if MARKER in text:
        spoken[name] = phonemes(text)
        samples, rate = kokoro.create(spoken[name], voice=voice, speed=speed, lang="en-us", is_phonemes=True)
    else:
        samples, rate = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(out / f"{name}.wav"), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())
    durations[name] = round(len(samples) / rate, 3)
(out / "durations.json").write_text(
    json.dumps(
        {
            "voice": voice,
            "speed": speed,
            "rate": rate,
            "texts": SEGMENTS,
            "captions": CAPTIONS,
            "phonemes": spoken,
            "durations": durations,
        },
        indent=2,
    )
)
for name, text in SEGMENTS.items():
    print(f"{name:4} {durations[name]:5.2f} s  {text}")
print("speech total:", round(sum(durations.values()), 2), "s")
