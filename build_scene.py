"""Compute the timeline from the lengths of the spoken segments and fill scene.tpl.html.

Writes timeline.json (start of every spoken segment and the end, in seconds) and scene.html.
The pauses are the holds below: the picture stays and nobody talks, so the viewer can look at it.
"""

import json
import re
from pathlib import Path

base = Path(__file__).parent

#: seconds of silence after a segment (gap) or of a picture that stays on screen (hold)
START = 0.5
GAPS = {"a1": 1.5, "a2": 0.3, "a3": 3.5, "b1": 0.3, "b2": 0.25, "b2b": 0.35, "b3": 0.3, "b4": 4.0, "b5": 1.5, "a4": 0.4}
END_HOLD = 3.0
ORDER = ["a1", "a2", "a3", "b1", "b2", "b2b", "b3", "b4", "b5", "a4", "z"]


def timeline(durations: dict[str, float]) -> dict[str, float]:
    """Return the start of every segment, and "end" for the end of the video."""
    result: dict[str, float] = {}
    now = START
    for name in ORDER:
        result[name] = round(now, 3)
        now += durations[name] + GAPS.get(name, 0.0)
    result["end"] = round(now + END_HOLD, 3)
    return result


durations = json.loads((base / "audio/durations.json").read_text())["durations"]
times = timeline(durations)
(base / "timeline.json").write_text(json.dumps(times, indent=2))

page = (base / "scene.tpl.html").read_text()
css = (base / "assets/robot.css").read_text()
svg = (base / "assets/robot.svg").read_text()
icon = (base / "assets/icon.svg").read_text()
icon = re.sub(r'width="96" height="96"', 'class="icon" width="96" height="96"', icon, count=1)
page = (
    page.replace("/*ROBOT_CSS*/", css)
    .replace("/*ROBOT_SVG*/", svg)
    .replace("/*ICON_SVG*/", icon)
    .replace("/*TIMELINE*/", json.dumps(times))
)
(base / "scene.html").write_text(page)
print("scene.html", len(page), "bytes; video length", times["end"], "s")
