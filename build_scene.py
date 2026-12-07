"""Compute the timeline from the lengths of the spoken segments and fill scene.tpl.html.

Writes timeline.json (start of every spoken segment, the scene start and the end, in seconds) and scene.html.
The pauses are the holds below: the picture stays and nobody talks, so the viewer can look at it.
The numbers of the bars and the cards come from numbers.json.
"""

import json
import re
from pathlib import Path

base = Path(__file__).parent

#: the title card is shown until SCENE; the scene fades in, the first sentence starts at START
SCENE = 5.0
START = 6.1
#: seconds of silence after a segment (gap) or of a picture that stays on screen (hold)
GAPS = {
    "a1": 1.0,   # the index graph stays
    "a1b": 2.0,  # read the four callers
    "a2": 0.2,
    "a2c": 0.2,
    "a2r": 0.2,
    "a2s": 0.2,
    "a2b": 0.4,
    "a3": 0.6,   # the cost bars
    "m1": 2.2,   # the card "How it was measured" stays so it can be read
    "b1": 0.3,
    "b2": 0.25,
    "b2b": 0.35,
    "b3": 0.3,
    "b4": 4.0,   # read the refusal
    "b5": 1.5,   # the result
    "c1": 3.5,   # the card "What it touches"
}
END_HOLD = 3.0
ORDER = ["a1", "a1b", "a2", "a2c", "a2r", "a2s", "a2b", "a3", "m1", "b1", "b2", "b2b", "b3", "b4", "b5", "c1", "z"]


def timeline(durations: dict[str, float]) -> dict[str, float]:
    """Return the start of every segment, "scene" and "end" (the end of the video)."""
    result: dict[str, float] = {"scene": SCENE}
    now = START
    for name in ORDER:
        result[name] = round(now, 3)
        now += durations[name] + GAPS.get(name, 0.0)
    result["end"] = round(now + END_HOLD, 3)
    return result


spoken = json.loads((base / "audio/durations.json").read_text())
times = timeline(spoken["durations"])
(base / "timeline.json").write_text(json.dumps(times, indent=2))

numbers = json.loads((base / "numbers.json").read_text())
data = {"numbers": numbers, "captions": spoken["captions"]}

page = (base / "scene.tpl.html").read_text()
css = (base / "assets/robot.css").read_text()
svg = (base / "assets/robot.svg").read_text()
icon = (base / "assets/icon.svg").read_text()
icon = re.sub(r'width="96" height="96"', 'class="icon" width="96" height="96"', icon, count=1)
page = (
    page.replace("/*ROBOT_CSS*/", css)
    .replace("/*ROBOT_SVG*/", svg)
    .replace("/*ICON_SVG*/", icon)
    .replace("/*ICON_SVG2*/", icon)
    .replace("/*TIMELINE*/", json.dumps(times))
    .replace("/*DATA*/", json.dumps(data))
)
(base / "scene.html").write_text(page)
print("scene.html", len(page), "bytes; video length", times["end"], "s")
