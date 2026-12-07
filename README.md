# fachwerk-mcp explainer video

A comic explainer video for [fachwerk-mcp](https://github.com/manfred-kaiser/fachwerk-mcp), about 90 seconds, English, with a narrator.

[![fachwerk-mcp explainer video](out/explainer.gif)](https://github.com/manfred-kaiser/fachwerk-mcp-video/releases/latest/download/explainer.mp4)

The animation above has no sound. [Download the video with sound (mp4)](https://github.com/manfred-kaiser/fachwerk-mcp-video/releases/latest/download/explainer.mp4).

<!-- Inline player with sound: drag out/explainer.mp4 into the editor of this README on github.com; GitHub inserts the player. Release files cannot be embedded as a player. -->

Copyright (c) 2026 Manfred Kaiser. All rights reserved. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Files

- Video: `out/explainer.mp4` (1280x720, 24 fps, H.264 and AAC) and `out/explainer.gif` (silent, 640 px). Poster image with a play button: `out/poster.png`. The files are published as assets of the releases.
- Voice: Kokoro-82M, voice `af_heart`, speed 1.0. "fachwerk" is spoken with phonemes (German "ch" as in "Bach").
- Robot: design A2 v2 of the bootstrap template of the author (`assets/robot.svg`, `assets/robot.css`, extracted by `extract_robot.py`).
- All numbers are in `numbers.json`; the spoken sentences are in `tts_segments.py`; the scene is `scene.tpl.html`.

## Story

0. Title card (no speech): symbol, name, the tagline of the README of fachwerk-mcp, the write gate, the clients.
1. What it is: files become an index; a lookup on ssh-mitm returns four callers (spoken: ssh-mitm, an open-source Python project).
2. What it brings: turns per task for four tasks, then the estimated API cost per task.
3. How it was measured: a card with the setup and the limits (spoken).
4. The write gate: a mistake of an agent from a real session, refused before anything is written, then the fix.
5. What it touches: a card with the scope.
6. End card: `uvx fachwerk-mcp init`.

The pauses (the picture stays, nobody talks) are in `GAPS` in `build_scene.py`. Narration and captions use the same sentences.

## What is real and what is not

| On screen | Status | Source |
|---|---|---|
| Turns and cost per task, four tasks | real, measured; means only, no intervals | README of fachwerk-mcp ("Fewer turns, lower cost") and its `docs/measurements-0.3.md`: Sonnet in Claude Code on ssh-mitm, own tools 8 runs per task, with fachwerk-mcp 5, 5, 5 and 8 runs, all 55 runs solved. Cost is an estimate at API prices. One model, one project. |
| The four callers in the lookup | real | `docs/measurements.md` ("the four real callers") |
| The lookup call `code_read` with `view=refs` | the interface of the current version; the answer is shortened (the label says so) | `docs/tool-interface.md` |
| The fourth task "Fix a real bug shown by an integration test" | real: a bug from the history of ssh-mitm (commit `d251374`), found by an integration test, found and fixed by the agent, no hint in the test, no git history | `docs/measurements-0.3.md` |
| The agent mistake: pattern `detect_deployment()` left the old parentheses, giving `detect_deployment(os.environ)()`; ty `not-callable` x2; tests passed | real, from an earlier measurement run (Claude Sonnet in Claude Code, headless, task `signature`, ssh-mitm) | `docs/measurements.md` ("New ty finding not reported"), `docs/why-ruff-and-ty.md` ("A real case") |
| The sticker "REAL SESSION" | the run was a real session of Claude Code with Claude Sonnet | same |
| The tool call in the terminal | reconstructed (the label says so) | No log of that run exists. The parameter names are those of `code_replace_in_files`; which tool the agent used is not recorded. |
| Refusal text "The pattern contains an empty group ..." | real text of the code of fachwerk-mcp | `src/fachwerk_mcp/code/regex_edit.py`, checked on 2026-12-07 by calling `compile_pattern("detect_deployment()")` (refused) and `compile_pattern(r"detect_deployment\(\)")` (accepted) |
| "The gate missed it then. It refuses it now." | real | `CHANGELOG.md` of fachwerk-mcp |
| The retry with `\(\)` and "applied" | illustrative | It follows the advice of the refusal text. Not a recording. |
| Card "What it touches", clients, tagline | taken from the README of fachwerk-mcp ("What you get", "Limits", "Install") | |
| File names in the index scene | illustrative | |

Not in the video on purpose: version numbers, intervals, the size of the tool descriptions, research papers.

fachwerk-mcp is still changing. Check tool names, the refusal text and the numbers again before a new release of the video.

## Rebuild

Short form: `./setup.sh` once (venv, model files, sha256 check), then `./build.sh` (about 10 minutes). `VOICE` and `SPEED` can be set, for example `SPEED=0.95 ./build.sh`.

Needs Chromium, Node 22 or newer (global `WebSocket`) and Python 3.13 with `kokoro-onnx` and `imageio-ffmpeg` in a venv. The long form:

```sh
python3 -m venv venv
venv/bin/pip install kokoro-onnx imageio-ffmpeg
# model files (Kokoro, Apache-2.0 according to the model card), not in git; sha256 in models.sha256
mkdir models
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -L -o models/kokoro-v1.0.onnx $B/kokoro-v1.0.onnx
curl -L -o models/voices-v1.0.bin  $B/voices-v1.0.bin

venv/bin/python tts_segments.py af_heart 1.0 audio      # wav files and durations.json
python3 -I build_scene.py                               # timeline.json and scene.html
node render.mjs $(python3 -c "import json;print(json.load(open('timeline.json'))['end'])") 24 frames
venv/bin/python make_video.py frames explainer          # out/explainer.mp4 and .gif
python3 -I make_poster.py frames/f0048.png out/poster.png 640 548 62    # poster from the title card (needs Pillow)
```

The timeline is computed from the length of the spoken segments plus the gaps and holds in `build_scene.py`. Change a sentence in `tts_segments.py` and the scenes follow.

## Update checklist (new numbers, tool names, sentences)

1. **Numbers:** edit `numbers.json` (turns and cost per task as [own tools, with fachwerk-mcp], the fine print, the task titles). The bars, the captions and the spoken sentences about the numbers follow. The build stops if a value with the tool is not lower than without, because the sentences say "down to" and "lower in all four"; then write those sentences by hand in `tts_segments.py`.
2. **Terminal text:** `CALL`, `CALL_FIXED_OLD`, `REFUSE` and the lookup in `scene.tpl.html`. Compare with the current tool interface (`docs/tool-interface.md`) and with `regex_edit.py` of fachwerk-mcp.
3. **Sentences:** every spoken sentence is in `tts_segments.py`. Write `{fachwerk}` where the name is spoken (the English voice reads it as "fatch-work"). The caption of a segment is made from the sentence; spoken forms like "S S H M I T M" are replaced by the written name in `tts_segments.py`.
4. **Pauses and order:** `GAPS` and `ORDER` in `build_scene.py`. A new segment needs an entry in `SEGMENTS`, in `ORDER` and a scene that uses its time `T.<name>`.
5. **Rebuild** with `./build.sh`, look at single frames (`node render.mjs <seconds> 24 preview 12.0,35.8` renders only the listed times), listen to the audio.
6. **Update the table** "What is real and what is not" above.

## Publish a new version

```sh
gh release create v1.1.0 out/explainer.mp4 out/explainer.gif out/poster.png --title "Explainer video v1.1.0" --notes "What changed"
```

The links with `releases/latest/download/<file>` keep working for the newest release. Release files are served as `application/octet-stream`; an image in a README that is shown on PyPI must come from `raw.githubusercontent.com` (type `image/png`), for example `https://raw.githubusercontent.com/manfred-kaiser/fachwerk-mcp-video/main/out/poster.png`. PyPI removes the `<video>` element and shows a README only after the next upload of a version.

## Notes

- Downloads were made without a proxy.
- `render.mjs` pauses all CSS animations and sets their time itself. The virtual time policy of Chromium stalled after about 24 frames.
- The hand drawn borders are drawn once as jittered paths (`sketchEdges` in the scene); an SVG displacement filter was too slow.
- The voice was not listened to by the agent that made the video. Judge the sound yourself.

## License

All rights reserved, see [LICENSE](LICENSE). Third-party parts are listed in [NOTICE](NOTICE).
