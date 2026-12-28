# code2vid

**Give any AI agent the brain of a professional video editor.**

code2vid is an agent skill that turns a creative brief into a rendered image or video — by
authoring code and executing it locally, or by editing real footage through a reproducible
JSON timeline. No AI image/video generation models, no paid APIs, no desktop editors.

```
brief -> plan -> scene code or timeline -> render -> inspect -> fix -> deliver
```

## Two engines, one skill

| Engine | Script | Use for |
|---|---|---|
| **Scene renderer** | `scripts/render_html.py` | original visuals: HTML/CSS/SVG/Canvas/WebGL/Three.js -> PNG/MP4/WebM/GIF |
| **Timeline renderer** | `scripts/render_timeline.py` | editing footage, images, text, audio from a timeline JSON |

They compose: render a scene to MP4, then use it as a clip in a timeline.

## Why code instead of a generator

| | code2vid | image/video model |
|---|---|---|
| Exact text | yes, verbatim | often garbled |
| Brand colours | exact hex | approximate |
| Reproducible | byte-identical re-renders | no |
| Editable | change one line, re-render | regenerate |
| Cost | local CPU | per-call API |
| Photorealism | no | yes |

Use code2vid for posters, thumbnails, social cards, editorial layouts, logos, diagrams, charts,
kinetic typography, explainers, product ads, motion graphics, 3D product scenes — and for
cutting, grading, captioning and mixing real footage. Do not use it for photoreal people,
animals or places.

## Install

```powershell
# 1. Python packages
python -m pip install -r requirements.txt

# 2. A browser: Chrome or Edge already installed is enough.
#    Otherwise (ask the user first):
python -m playwright install chromium

# 3. ffmpeg + ffprobe on PATH (video, audio, probing, timeline rendering)
ffmpeg -version
```

Then copy or symlink this folder into your agent's skills directory:

```
.claude/skills/code2vid/      (Claude Code)
~/.codex/skills/code2vid/     (Codex CLI)
~/.claude/skills/code2vid/    (Claude Desktop)
```

`SKILL.md` is the entry point. See `references/agent-compatibility.md` for what was tested.

## Quick start — original visuals

```powershell
# still: 1080x1350 at 2x -> 2160x2700 PNG
python scripts\render_html.py --html assets\scene.html --out poster.png --width 1080 --height 1350

# video: 6 s, 30 fps, 1080x1920, with QA artifacts
python scripts\render_html.py --html assets\scene.html --out teaser.mp4 `
  --width 1080 --height 1920 --fps 30 --duration 6 `
  --contact-sheet teaser-contact.jpg --key-frames keys

# automated QA (exit 1 on a blocking issue)
python scripts\qa_check.py --html assets\scene.html --width 1080 --height 1350 --out poster.png
```

`assets/scene.html` is a working starter with the spec comment, tokens, beat table and `__seek`.

## Quick start — footage editing

```powershell
# 1. analyze the source before editing
python scripts\media_analyze.py --input clip.mp4 --out analysis.json --contact-sheet clip-sheet.jpg

# 2. create and validate a timeline
python scripts\timeline.py new --out project.json --width 1920 --height 1080 --fps 30
python scripts\timeline.py validate project.json

# 3. render with an export profile (ffprobe-verified)
python scripts\render_timeline.py --timeline project.json --out final.mp4 `
  --profile youtube-1080p --contact-sheet sheet.jpg --metadata report.json

# 4. inspect the result
python scripts\inspect_video.py --input final.mp4 --contact-sheet sheet.jpg --closeups crops
```

Timeline schema, transitions, effects, ducking and subtitles: `knowledge/06-timeline-engine.md`.

## What's in the box

```
SKILL.md                     agent entry point: routing, workflows, modes, reference map
README.md                    this file
CHANGELOG.md                 version history
LICENSE                      MIT
SECURITY.md                  what the renderer does and does not protect
CONTRIBUTING.md              how to contribute
PLAN.md / PROGRESS.md        upgrade plan and resumable checklist
requirements.txt             playwright + pillow + numpy
scripts/
  render_html.py             scene renderer: HTML -> PNG/JPG/MP4/WebM/GIF
  qa_check.py                objective QA: layout, contrast, frames, determinism, file specs
  timeline.py                timeline engine: schema, validation, trim/split/move/duplicate/speed
  render_timeline.py         timeline renderer: multi-track edit, transitions, audio, subtitles
  media_analyze.py           media analysis: fps/VFR, loudness, scenes, exposure, flicker
  color_tools.py             histogram/waveform/parade/vectorscope charts, shot matching
  audio_tools.py             loudness targets, waveform preview, mixing chain recipes
  subtitles.py               SRT/VTT validate/shift/rescale, ASS burn-in conversion
  inspect_video.py           footage QA: black/freeze/flicker/duplicates, close-ups
  reference_media.py         image/video reference contact sheets
  music_sync.py              audio onset candidates and estimated BPM
  package_skill.py           rebuilds code2vid.skill (zip)
assets/
  scene.html                 starter scene (still + video)
  components/*.js            20 deterministic visual components
  styles/*.css               18 style token presets
  three/*.html               5 Three.js templates (turntable, logo, exploded, flyby, glTF)
  vendor/                    vendored Three.js r170 (MIT, offline)
knowledge/                   professional editing deep-dives (16-section format)
  01..27 numbered docs + genres/ (15 playbooks) + README index
references/                  operational docs + design/ craft guides (29 files)
presets/export-profiles.json platform export profiles
benchmarks/                  22 prompt tasks + 12 rendered benchmark videos (benchmarks/videos/)
showcase/                    local gallery (index.html + build_manifest.py)
tests/                       unittest suite (72 tests)
```

## CLI reference

### `scripts/render_html.py`

| Flag | Default | Notes |
|---|---|---|
| `--html` `--out` `--width` `--height` | required | output extension picks still vs video |
| `--mode` | – | `fast` / `balanced` / `professional` / `cinematic` (aliases: `pro`, `extreme`) |
| `--scale` | 2 (stills) | device scale factor; video is always 1 |
| `--supersample N` | 1 | render N x larger, Lanczos downsample |
| `--motion-blur N` | 1 | video: N sub-frames per frame (180-degree shutter) |
| `--time S` | 0 | still: seek the timeline before capture |
| `--fps` `--duration` | 30 / – | video timing |
| `--crf` `--preset` | 17 / medium | x264 quality |
| `--frame-format` `--frame-quality` | jpg / 95 | intermediate frames |
| `--transparent` | off | PNG stills, WebM video |
| `--audio FILE` | – | repeatable; mixed with `amix` |
| `--audio-fade-in/out` `--audio-delay` `--audio-gain` `--loudnorm` | 0.1 / 0.6 / 0 / 0 / off | audio shaping |
| `--contact-sheet PATH` `--sheet-frames` `--sheet-cols` `--sheet-width` | – / 6 / 3 / 520 | QA contact sheet |
| `--key-frames DIR` `--key-times "0,1.5,3"` | – | full-res PNG key frames |
| `--frames-dir DIR` | temp | keep intermediate frames |
| `--workers N\|auto` | auto | parallel render workers |
| `--cache-dir DIR` `--no-cache-reuse` | – | reuse frames across runs |
| `--gpu` | off | try hardware rasterization (opt-in) |
| `--allow-net` `--asset-root DIR` | blocked / – | network + extra asset roots |
| `--timeout` `--frame-timeout` `--max-pixels` `--max-frames` | 30 / 60 / 40 MP / 7200 | limits |
| `--strict` | off | page errors become fatal |
| `--metadata PATH` `--json` | – | machine-readable render report |
| `--browser` `--browser-path` `--ffmpeg` `--ffprobe` | auto / – | environment overrides |
| `--quiet` `--version` | – | |

### `scripts/render_timeline.py`

| Flag | Default | Notes |
|---|---|---|
| `--timeline` `--out` | required | timeline JSON -> .mp4/.webm/.mov/.gif |
| `--profile` | timeline `export.profile` | `presets/export-profiles.json` |
| `--mode` | – | `fast` / `balanced` / `professional` / `extreme` |
| `--width` `--height` `--fps` `--crf` `--preset` | profile | overrides |
| `--audio-bitrate` `--loudnorm` `--no-loudnorm` | profile | audio overrides |
| `--contact-sheet` `--key-frames` `--key-times` `--png-sequence` | – | QA artifacts |
| `--metadata` `--json` `--quiet` | – | render report |
| `--keep-temp` `--temp-dir` | – | intermediates |

### Other tools

- `scripts/timeline.py` — `new`, `validate`, `info`, `trim`, `split`, `move`, `duplicate`, `speed`.
- `scripts/media_analyze.py` — `--input`, `--out`, `--contact-sheet`, `--thumbs-dir`, `--samples`, `--scene-threshold`, `--json`.
- `scripts/color_tools.py` — `analyze --input --charts DIR`, `charts --input --out DIR`, `match --input A --input B`.
- `scripts/audio_tools.py` — `analyze --input --waveform`, `loudness --input --target -14`, `chain --preset voice|music|podcast|broadcast|ducking`.
- `scripts/subtitles.py` — `validate`, `convert --out .ass`, `shift --offset`, `rescale --factor`, `to-vtt`, `to-srt`.
- `scripts/inspect_video.py` — `--input`, `--out`, `--contact-sheet`, `--key-frames`, `--key-times`, `--closeups`, `--strict`, `--json`.
- `scripts/qa_check.py` — scene QA: text off-canvas/clipped/too small/overlapping, 9:16 safe area,
  measured contrast, blank/frozen frames, determinism, JS errors, missing assets, output specs.

## Scene contract

- The page is exactly `--width x --height` CSS pixels: `html, body { margin:0; width:Wpx; height:Hpx; overflow:hidden; }`.
- Video: expose `window.__seek(ms)` that sets **every** animated property from scratch. No timers,
  no `requestAnimationFrame` loops, no `Date.now()`, no unseeded `Math.random()`.
- Optional `window.__ready` (Promise) for async assets.
- CSS/Web Animations and SVG SMIL are paused and seeked automatically.
- Components: `<script src="/__skill__/components/timeline.js"></script>` (load first).
- Styles: `<link rel="stylesheet" href="/__skill__/styles/premium-product.css">`.
- 3D: import map maps `three` to `/__skill__/vendor/three.module.min.js` (see `assets/three/`).

## Knowledge library

`knowledge/` holds the professional editing intelligence in a 16-section format (objective,
theory, selection criteria, inputs, math, workflow, code, parameters, best practices, amateur
mistakes, failure detection, corrections, checklist, acceptance criteria, cross-references,
sources). Start at `knowledge/README.md` for the index. `knowledge/genres/` has 15 playbooks.

## Performance

Measured on a 12-core Windows 11 machine, 1080x1920, 30 fps, 240 frames (8 s), Chrome headless:

| Workers | Render time | Throughput |
|---|---|---|
| 1 | 34.0 s | 7.1 fps |
| 2 | 18.4 s | 13.1 fps (1.85x) |
| 4 | 9.8 s | 24.6 fps (3.49x) |

`--gpu` was **slower** on this machine (25.2 s at 4 workers) — software rasterization is the
default and is not a bottleneck for 2D scenes. `--cache-dir` makes a re-render with unchanged
frames near-instant. Full numbers and methodology: `benchmarks/results/`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `E_NO_PLAYWRIGHT` | `python -m pip install playwright` (ask first) or use the manual Chrome route in `references/render-recipes.md` |
| `E_NO_BROWSER` | install Chrome/Edge, pass `--browser-path`, or `python -m playwright install chromium` |
| `E_NO_FFMPEG` | install ffmpeg; frames are kept in the frames dir |
| `E_NO_SEEK` | add `window.__seek(ms)` to the page |
| `E_PAGE_ERROR` | a JS exception; run without `--strict` to see the WARN lines |
| blank / stale frames | await assets via `window.__ready`, drive everything from `__seek` |
| text in a fallback font | the family is not installed; check `document.fonts.check(...)` |
| text clipped | cut copy 20-30%, add line breaks, step down one size |
| banding in dark gradients | add 2-4% grain, more stops, CRF 14-16 |
| render too slow | `--mode fast`, `--workers auto`, `--cache-dir`, lower resolution while drafting |
| timeline `E_OVERLAP` | clips must not overlap; use `transition_in` |
| timeline `E_MISSING_SOURCE` | fix the `source` path (relative to the timeline file) |
| timeline `VERIFY ISSUE` | check profile vs. timeline canvas and clip durations |

More: `references/render-recipes.md` §9.

## Tests

```powershell
python -m unittest discover -s tests -v
```

72 tests: 42 integration tests for the scene renderer + QA, 30 for the timeline engine,
subtitles, media analysis, render smoke, determinism and error handling. CI runs them on
Ubuntu, Windows and macOS (`.github/workflows/ci.yml`).

## Benchmarks and showcase

- `benchmarks/` — 22 standardized prompt tasks, rubric, harness, measured results.
- `benchmarks/videos/` — the 12 rendered benchmark videos (scene + timeline engines),
  procedural footage generator, harness and measured results.
- `showcase/index.html` — local gallery of the rendered benchmark videos with real specs
  (`python showcase/build_manifest.py` refreshes it from the latest run).

## License

MIT — see `LICENSE`. Vendored Three.js r170 is MIT (`assets/vendor/THREE-LICENSE.txt`).


