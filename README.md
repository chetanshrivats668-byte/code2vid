# code2vid

**Make images and videos by writing code — no AI image or video generation models.**

code2vid is an agent skill that turns a creative brief into a rendered PNG or MP4 by authoring
HTML/CSS/SVG/Canvas/WebGL and executing it locally. The output is deterministic, editable and
reproducible: change the copy, the palette or the timing and re-render with one command.

```
brief  ->  spec  ->  scene code  ->  render  ->  inspect  ->  fix  ->  deliver
```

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
kinetic typography, explainers, product ads and motion graphics. Do not use it for photoreal
people, animals or places.

## Install

```powershell
# 1. Python packages
python -m pip install -r requirements.txt

# 2. A browser: Chrome or Edge already installed is enough.
#    Otherwise (ask the user first):
python -m playwright install chromium

# 3. ffmpeg + ffprobe on PATH (video, audio, probing)
ffmpeg -version
```

Then copy or symlink this folder into your agent's skills directory:

```
.claude/skills/code2vid/      (Claude Code)
~/.codex/skills/code2vid/     (Codex CLI)
~/.claude/skills/code2vid/    (Claude Desktop)
```

`SKILL.md` is the entry point. See `references/agent-compatibility.md` for what was tested.

## Quick start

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

## What's in the box

```
SKILL.md                     agent entry point: 11-step workflow, modes, reference map
README.md                    this file
CHANGELOG.md                 version history
requirements.txt             playwright + pillow
scripts/
  render_html.py             renderer: HTML -> PNG/JPG/MP4/WebM/GIF
  qa_check.py                objective QA: layout, contrast, frames, determinism, file specs
  reference_media.py         image/video reference contact sheets for visual inspection
  music_sync.py              audio onset candidates and estimated BPM for scene timing
  package_skill.py           rebuilds code2vid.skill (zip)
assets/
  scene.html                 starter scene (still + video)
  components/*.js            20 deterministic visual components
  styles/*.css               18 style token presets
references/
  quality-playbook.md        craft rules, spec template, easing, defect->fix
  render-recipes.md          commands, templates, Pillow fallback, audio, troubleshooting
  qa-checklist.md            inspection loop and delivery gate
  quality-modes.md           what fast/balanced/professional/cinematic change
  styles.md                  18 styles: composition, type, colour, motion, pitfalls
  components.md              component APIs and pitfalls
  security.md                what the renderer does and does not protect
  platform-notes.md          Windows / macOS / Linux specifics
  agent-compatibility.md     tested vs expected agents
  design/*.md                20 design references (typography, colour, motion, ...)
benchmarks/                  22 tasks, rubric, harness, measured results
tests/                       unittest suite (renderer + QA)
```

## CLI reference

### `scripts/render_html.py`

| Flag | Default | Notes |
|---|---|---|
| `--html` `--out` `--width` `--height` | required | output extension picks still vs video |
| `--mode` | – | `fast` / `balanced` / `professional` / `cinematic` |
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

Exit codes: `0` ok, `1` render error, `2` usage error. Error codes are listed in
`references/security.md`.

### `scripts/qa_check.py`

```powershell
python scripts\qa_check.py --html scene.html --width 1080 --height 1920 --duration 6 --out teaser.mp4
```

Checks: text off-canvas, clipped, too small, overlapping, 9:16 safe area, **measured contrast**,
blank frames, frozen frames, "nothing moves", determinism, JS errors, missing assets, blocked
network, output dimensions/duration/fps/codec/pix_fmt/audio. `--json` for machine output,
`--strict` to fail on P1, `--no-contrast` to skip the contrast pass.

### `scripts/reference_media.py`

Create a contact sheet from one or more user-provided images or videos. Video frames are sampled
evenly; images are included once. The sheet is for visual inspection and does not modify a scene.

```powershell
python scripts\reference_media.py --reference moodboard.png --reference sample-clip.mp4 `
  --out reference-sheet.jpg
```

Use `--frames-per-video 8` to sample more moments. Requires Pillow and FFmpeg/FFprobe for video.

### Motion curves and music sync

`assets/components/timeline.js` includes editable cubic-Bezier velocity curves and a speed helper.
For a local soundtrack, generate reviewable onset candidates:

```powershell
python scripts\music_sync.py --audio track.wav --out music-sync.json
```

Copy chosen `onsets_seconds` into the scene's beat table and pass the same track to
`render_html.py --audio track.wav`. Detection is an aid; confirm the chosen markers by listening.

## Scene contract

- The page is exactly `--width x --height` CSS pixels: `html, body { margin:0; width:Wpx; height:Hpx; overflow:hidden; }`.
- Video: expose `window.__seek(ms)` that sets **every** animated property from scratch. No timers,
  no `requestAnimationFrame` loops, no `Date.now()`, no unseeded `Math.random()`.
- Optional `window.__ready` (Promise) for async assets.
- CSS/Web Animations and SVG SMIL are paused and seeked automatically.
- Components: `<script src="/__skill__/components/timeline.js"></script>` (load first).
- Styles: `<link rel="stylesheet" href="/__skill__/styles/premium-product.css">`.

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

More: `references/render-recipes.md` §9.

## Tests

```powershell
python -m unittest discover -s tests -v
```

42 integration tests covering the CLI contract, still/video outputs, transparency, determinism,
network blocking, error codes, caching, audio muxing, and every QA detection. CI runs them on
Ubuntu, Windows and macOS (`.github/workflows/ci.yml`).

## Benchmarks

`benchmarks/` contains 22 standardized prompt tasks, a scoring rubric, a harness, and measured
results. The skill workflow builds each deliverable from the user's current brief and requirements.

## License

Not yet specified by the repository owner. Do not redistribute without their permission.
