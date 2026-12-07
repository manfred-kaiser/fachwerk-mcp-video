"""Extract the robot (svg and css rules) from the compiled theme of the bootstrap template.

Usage: python extract_robot.py <dist dir> <out dir>
Writes robot.svg (the figure) and robot.css (rules whose selector or animation name has "bot", the tokens, and the keyframes it uses).
"""

import re
import sys
from pathlib import Path

dist = Path(sys.argv[1])
out = Path(sys.argv[2])
css = (dist / "assets/css/theme.css").read_text()
page = (dist / "components-assistant-bot.html").read_text()


def blocks(text: str) -> list[tuple[str, str]]:
    """Split a stylesheet into (prelude, body) pairs at depth 0."""
    result = []
    depth = 0
    start = 0
    head = 0
    for index, char in enumerate(text):
        if char == "{":
            if depth == 0:
                head = index
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                result.append((text[start:head].strip(), text[head : index + 1]))
                start = index + 1
    return result


ROBOT = re.compile(r"bot-|app-bot")   # rules of the robot only (a plain "bot" also matches Bootstrap's "...-bottom")
kept = []
for prelude, body in blocks(css):
    if prelude.startswith("@keyframes"):
        if ROBOT.search(prelude):
            kept.append(prelude + body)
    elif prelude.startswith("@media"):
        inner = [(p, b) for p, b in blocks(body[1:-1]) if ROBOT.search(p)]
        if inner:
            kept.append(prelude + "{" + "".join(p + b for p, b in inner) + "}")
    elif ROBOT.search(prelude) or "--app-bot" in body:
        kept.append(prelude + body)

tokens = {}
for name in ("--bs-body-bg", "--bs-primary", "--bs-danger", "--bs-success"):
    match = re.search(re.escape(name) + r":\s*([^;}]+)", css)
    tokens[name] = match.group(1).strip() if match else ""

(out / "robot.css").write_text(
    ":root{" + "".join(f"{k}:{v};" for k, v in tokens.items() if v) + "}\n" + "\n".join(kept) + "\n"
)
figure = re.search(r"<svg class=\"app-bot app-bot-mittel.*?</svg>", page, re.S)
(out / "robot.svg").write_text(figure.group(0) if figure else "")
print(f"{len(kept)} css blocks, svg {len(figure.group(0)) if figure else 0} chars, tokens {tokens}")
