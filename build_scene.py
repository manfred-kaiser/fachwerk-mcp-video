"""Fill scene.tpl.html with the robot css and svg and the project icon: writes scene.html."""

import re
from pathlib import Path

base = Path(__file__).parent
page = (base / "scene.tpl.html").read_text()
css = (base / "assets/robot.css").read_text()
svg = (base / "assets/robot.svg").read_text()
icon = (base / "assets/icon.svg").read_text()
icon = re.sub(r'width="96" height="96"', 'class="icon" width="96" height="96"', icon, count=1)
page = page.replace("/*ROBOT_CSS*/", css).replace("/*ROBOT_SVG*/", svg).replace("/*ICON_SVG*/", icon)
(base / "scene.html").write_text(page)
print("scene.html", len(page), "bytes")
