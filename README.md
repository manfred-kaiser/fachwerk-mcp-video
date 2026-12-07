# fachwerk-mcp explainer video

A comic explainer video for fachwerk-mcp, 46.9 seconds, with a narrator. Private working repository, not published.

- Result: `out/explainer.mp4` (1280x720, 24 fps, H.264 and AAC, 3.8 MB) and `out/explainer.gif` (silent, 640 px, 2.9 MB).
- Language: English. Voice: Kokoro-82M, voice `af_heart`, speed 1.0.
- Robot: design A2 v2 of the bootstrap template (`assets/robot.svg` and `assets/robot.css`, extracted by `extract_robot.py`).
- Pauses: the picture stays and nobody talks after the index (1.5 s), the numbers (3.5 s), the refusal (4 s), the fix (1.5 s) and on the end card (3 s). See `GAPS` in `build_scene.py`.
- `out/teaser.*` was an earlier 10 second version and is kept in the history only.

## Story

1. What it is: Python files become an index of functions, classes and methods.
2. What it brings: turns with and without the tools (two bar pairs, with the fine print).
3. The write gate: an agent mistake from a real session, refused before anything is written, then the fix.
4. End card: `uvx fachwerk-mcp init`, "Python only. Beta. Runs locally."

Narration (`tts_segments.py`) and captions (`CAPTIONS` in `scene.tpl.html`) use the same sentences.

## What is real and what is not

| On screen | Status | Source |
|---|---|---|
| Turns: callers 5 to 6 against 2 to 3, rename 12 to 17.7 against 4 to 5; "every run solved"; "no difference on a bug fix" | real, measured | fachwerk-mcp `README.md` and `docs/measurements.md` (Claude Code, ssh-mitm commit d516621, 139 files, 2 to 3 runs per cell). The bars end at the highest value of each range. |
| The agent mistake: pattern `detect_deployment()` left the old parentheses, giving `detect_deployment(os.environ)()`; ty `not-callable` x2; tests passed | real, from a measurement run (Claude Sonnet in Claude Code, headless, `signature` task, ssh-mitm) | `docs/measurements.md` ("New ty finding not reported"), `docs/why-ruff-and-ty.md` ("A real case") |
| The sticker "REAL SESSION" | the run was a real session of Claude Code with Claude Sonnet | same |
| The tool call in the terminal | reconstructed (the label says so) | No log of the run exists (the runs used `--no-session-persistence`). The parameter names are those of `code_replace_in_files`; which tool the agent used is not recorded. |
| Refusal text "The pattern contains an empty group ..." | real text of the current code | `src/fachwerk_mcp/code/regex_edit.py`, checked on 2026-12-07 by calling `compile_pattern("detect_deployment()")` (refused) and `compile_pattern(r"detect_deployment\(\)")` (accepted); `tests/code/test_regex_edit.py` passed (35 tests) |
| "The gate missed it then. It refuses it now." | real | `CHANGELOG.md` (empty group refused), measurement document |
| The retry with `\(\)` and "applied" | illustrative | It follows the advice in the refusal text. Not a recording. |
| The file names in the index scene | illustrative | |

Not in the video on purpose: the size of the tool descriptions (it changes with the rebuild of fachwerk-mcp) and the setup of ty.

fachwerk-mcp was being rebuilt when this was made. Check tool names, the refusal text and the numbers again before publishing.

## Rebuild

Short form: `./setup.sh` once (venv, model files, sha256 check), then `./build.sh` (about 6 minutes). `VOICE` and `SPEED` can be set, for example `SPEED=0.95 ./build.sh`.

Needs Chromium, Node 22 or newer (global `WebSocket`), Python 3.13 with `kokoro-onnx` and `imageio-ffmpeg` in a venv. The long form:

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
```

The timeline is computed from the length of the spoken segments plus the gaps and holds in `build_scene.py`. Change a sentence in `tts_segments.py` and the scenes follow.

## Update checklist (new numbers, new tool names, new sentences)

1. **Numbers:** the bars and their labels are in `scene.tpl.html` (`chartScene`, the `.val` texts in the chart markup, the fine print in `#print`). Update the sentences about them in `tts_segments.py` (`a2`, `a3`) and in `CAPTIONS`.
2. **Terminal text:** `CALL`, `CALL_FIXED_OLD` and `REFUSE` in `scene.tpl.html`. Compare with the current tool signature (`code_replace_in_files`) and with `src/fachwerk_mcp/code/regex_edit.py` of fachwerk-mcp.
3. **Sentences:** every spoken sentence is in `tts_segments.py`; the caption of the same segment is in `CAPTIONS` (written readable, for example "fachwerk-mcp" where the voice says "fachwerk M C P"). Keep both in step.
4. **Pauses and order:** `GAPS` and `ORDER` in `build_scene.py`. A new segment needs an entry in `SEGMENTS`, in `ORDER` and a scene that uses its time `T.<name>`.
5. **Rebuild** with `./build.sh`, look at single frames (`node render.mjs <seconds> 24 preview 1.7,5.1` renders only the listed times), listen to the audio.
6. **Update the table** "What is real and what is not" above.

## Notes

- Downloads were made without a proxy.
- `render.mjs` pauses all CSS animations and sets their time itself. The virtual time policy of Chromium stalled after about 24 frames.
- The SVG displacement filter for the hand drawn borders was too slow. The borders are drawn once as jittered paths (`sketchEdges` in the scene).
- The voice was not listened to by the agent that generated the video. Judge the sound yourself.
