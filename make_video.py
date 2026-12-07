"""Encode the video from the frames and mix the spoken segments at their start times.

Usage: python make_video.py <frames dir> <out name>
Needs timeline.json and audio/*.wav (see build_scene.py and tts_segments.py) and imageio-ffmpeg.
"""

import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

base = Path(__file__).parent
frames = Path(sys.argv[1])
name = sys.argv[2]
timeline = json.loads((base / "timeline.json").read_text())
end = timeline["end"]
segments = [key for key in timeline if key not in ("end", "scene")]
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
out = base / "out"
out.mkdir(exist_ok=True)

inputs = ["-framerate", "24", "-i", str(frames / "f%04d.png")]
filters = []
for index, key in enumerate(segments, start=1):
    inputs += ["-i", str(base / "audio" / f"{key}.wav")]
    delay = int(timeline[key] * 1000)
    filters.append(f"[{index}]adelay={delay}|{delay}[s{index}]")
labels = "".join(f"[s{i}]" for i in range(1, len(segments) + 1))
filters.append(f"{labels}amix=inputs={len(segments)}:normalize=0,aresample=44100,apad=whole_dur={end}[aud]")

subprocess.run(
    [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filters),
     "-map", "0:v", "-map", "[aud]", "-t", str(end), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
     "-r", "24", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out / f"{name}.mp4")],
    check=True,
)
subprocess.run(
    [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(frames / "f%04d.png"),
     "-vf", "fps=10,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=bayer:bayer_scale=4",
     "-loop", "0", str(out / f"{name}.gif")],
    check=True,
)
print("written", out / f"{name}.mp4", "and", out / f"{name}.gif", f"({end} s)")
