# Changelog

All notable changes to code2vid. Format follows [Keep a Changelog](https://keepachangelog.com/).

## [3.0.0] — 2026-12-28

The "professional video editor" release: footage editing, a timeline engine, colour/audio/
subtitle tooling, a knowledge library, 3D templates and 12 rendered benchmark videos.

### Added — footage-editing engine (`scripts/`)
- `timeline.py` — JSON timeline engine: multi-track schema (video/audio/image/text/graphics),
  frame/time math, validation (`E_OVERLAP`, `E_MISSING_SOURCE`, `E_TRANSITION_DUR`, …),
  trim/split/move/duplicate/speed operations, CLI.
- `render_timeline.py` — timeline renderer: per-clip trim/speed/fit/effects, xfade transitions,
  text overlays (Pillow), image/video overlays with fades, audio mix with ducking
  (`sidechaincompress`) and loudnorm, subtitle burn-in, export profiles, ffprobe verification,
  contact sheet / key frames / PNG sequence, JSON render report.
- `media_analyze.py` — Stage-2 media analysis: ffprobe facts, VFR heuristic, EBU R128 loudness,
  black/freeze/silence/scene detection, luma/colour/sharpness stats, frame-difference series
  (duplicates, flicker), contact sheet + thumbnails, issues with fix hints.
- `color_tools.py` — histogram, waveform, RGB parade, vectorscope charts; shot-match suggestions
  (`eq`/`colorbalance` chains toward the median look).
- `audio_tools.py` — loudness targets, waveform preview, peak/clip detection, mixing chain recipes.
- `subtitles.py` — SRT/VTT parse/validate/shift/rescale, ASS conversion for styled burn-in,
  reading-speed and line-length checks.
- `inspect_video.py` — footage-side QA: black/freeze/flicker/duplicate/loudness checks,
  contact sheet, key frames, 2x close-up crops.
- `presets/export-profiles.json` — youtube-1080p/4k, vertical-1080p, square-1080, portrait-4x5,
  cinema-21x9, web-720p, archival, interchange (ProRes), transparent-webm, gif.

### Added — components and 3D
- `timeline.js`: elastic/back/circ/quart easings, `anticipate`, `overshoot`, `spring`,
  `criticallyDamped`.
- `transitions.js`: `whip`, `zoom`, `light`, `morph` kinds added.
- `camera.js`: full rig — dolly/truck/pedestal/pan/tilt/orbit/crane/follow, `rackFocus`,
  `parallax` layers, `focal` length zoom, `fovScale`.
- `physics.js`: `drag`, `pendulum`, `collide`.
- Vendored Three.js r170 + RoomEnvironment + GLTFLoader (`assets/vendor/`, MIT).
- 3D templates: `assets/three/turntable.html`, `logo-reveal.html`, `exploded-view.html`,
  `flyby.html`, `gltf-viewer.html` (GLB/glTF models).

### Added — knowledge library (`knowledge/`)
- 17 numbered deep-dives in the 16-section format: creative brief, storytelling, media analysis,
  editing theory, timeline engine, cuts & transitions, animation curves, cinematic camera,
  masking & tracking, compositing, colour science, colour grading, audio mixing, beat
  synchronization, subtitles, temporal consistency, self-correction.
- 15 genre playbooks (`knowledge/genres/`): product ad, luxury, YouTube long-form, short-form
  vertical, documentary, gaming montage, anime-style, music video, educational explainer,
  mathematical animation, corporate motion graphics, technology launch, trailer, animated
  presentation, data visualization.

### Added — benchmarks, showcase, docs
- 12 rendered benchmark videos (`benchmarks/videos/`): 9 scene (2 Three.js 3D) + 3 timeline edits,
  procedural footage/audio generator, harness, measured results, contact sheets.
- `showcase/` — local gallery (`index.html`, `build_manifest.py`, manifest from real run data).
- `LICENSE` (MIT), `SECURITY.md`, `CONTRIBUTING.md`, `PLAN.md`, `PROGRESS.md`.
- `tests/test_timeline.py` — 30 tests (timeline math/validation, subtitles, media analysis,
  render smoke, determinism, error handling).
- SKILL.md: task routing, footage-editing workflow, quality-mode aliases (FAST/BALANCED/PRO/EXTREME),
  knowledge reference map, footage output contract.

### Changed
- `requirements.txt` adds `numpy` (analysis tools).
- `package_skill.py` includes `knowledge/`, `presets/`, `LICENSE`, `SECURITY.md`.
- CI compiles all scripts and runs a timeline smoke render.

## [Unreleased] — 2.0.0 follow-ups

### Added
- `scripts/reference_media.py` builds a contact sheet from user-provided local image and video
  references; video frames are sampled evenly for visual inspection.
- `scripts/music_sync.py` analyzes user-provided audio for editable onset candidates and a rough BPM estimate.
- `timeline.js` adds cubic-Bezier motion curves and an approximate instantaneous speed helper.
- Skill workflow guidance for using reference media to inform original scene design.

## [2.0.0] — 2026-12-26

The "professional production" release: automated QA, a component library, a style system,
design references, examples, benchmarks and a hardened renderer.

### Added — renderer (`scripts/render_html.py`)
- **Security**: virtual origin (`http://code2vid.local/`) with a request interceptor that serves
  only the scene folder, the skill's `assets/` (`/__skill__/...`) and `--asset-root`; external
  requests are aborted and reported; `--allow-net` opt-in.
- **Reliability**: `pageerror` / `console.error` capture, missing-asset detection, `--strict`,
  structured error codes (`E_BAD_ARGS`, `E_NO_PLAYWRIGHT`, `E_NO_BROWSER`, `E_NO_FFMPEG`,
  `E_FFMPEG_FAIL`, `E_NO_SEEK`, `E_PAGE_ERROR`, `E_NO_PILLOW`), exit codes 0/1/2.
- **Determinism**: `--force-color-profile=srgb`, `--font-render-hinting=none`, `--disable-lcd-text`,
  `--enable-unsafe-swiftshader`; SVG SMIL seeking; single round-trip seek.
- **Performance**: `--workers N|auto` parallel frame rendering (measured 3.49x at 4 workers),
  `--cache-dir` frame reuse keyed by scene content + params + asset mtimes, `--quiet`.
- **Quality**: `--mode fast|balanced|professional|cinematic`, `--supersample N`, `--motion-blur N`
  (180-degree shutter), `--key-frames DIR --key-times`, `--sheet-cols`, `--sheet-width`.
- **Outputs**: `.webm` (VP9, optional alpha) and `.gif` in addition to `.mp4`; `--transparent` for
  PNG stills and WebM video.
- **Audio**: repeatable `--audio` (mixed with `amix`), `--audio-fade-in`, `--audio-fade-out`,
  `--audio-delay`, `--audio-gain`, `--loudnorm`.
- **Limits**: `--max-pixels`, `--max-frames`, `--frame-timeout`, validated ranges for
  width/height/fps/crf/scale/supersample/motion-blur/quality.
- **Metadata**: `--metadata PATH` and `--json` (version, scene hash, params, timings, probe,
  page info, errors).
- `--gpu` opt-in hardware rasterization with software fallback; `--browser-path`, `--ffprobe`.

### Added — QA (`scripts/qa_check.py`)
- Objective checks: text off-canvas, clipped, too small, overlapping, 9:16 safe area, **measured
  WCAG contrast against the real backdrop**, blank frames, frozen frames, "nothing moves",
  determinism, JS errors, missing assets, blocked network, output dimensions/duration/fps/codec/
  pix_fmt/audio.
- `--json`, `--strict`, `--no-contrast`, `--times`, `--duration`, `--samples`, fix hints per issue.

### Added — components (`assets/components/`, 20 modules)
`timeline, particles, backgrounds, gradient-mesh, grain, glow, lighting, glass, kinetic-type,
charts, infographics, morph, camera, transitions, parallax, physics, product, math, textures,
diagrams` — dependency-free, seeded, pure functions of time.

### Added — styles (`assets/styles/`, 18 presets + `references/styles.md`)
`minimalist, cinematic, editorial, documentary, premium-product, futuristic, retro, pixel-art,
hand-drawn, flat-illustration, isometric, educational, motion-graphics, brutalist, corporate,
abstract, luxury, procedural-3d`.

### Added — design references (`references/design/`, 20 files)
typography, color, composition, grid-spacing, branding, cinematography, lighting,
animation-principles, motion-graphics, storyboarding, graphics-2d-3d, data-visualization,
educational-animation, character-animation, product-ads, generative-art, shaders-vfx,
sound-design, accessibility, visual-quality.

### Added — docs and infrastructure
- `SKILL.md` rewritten around an explicit 11-step workflow with progressive disclosure.
- `README.md`, `CHANGELOG.md`, `requirements.txt`, `.gitignore`, `references/quality-modes.md`,
  `references/security.md`, `references/platform-notes.md`, `references/agent-compatibility.md`,
  `references/components.md`, `assets/scene.html` starter.
- `tests/` — 42 integration tests (renderer + QA) and fixtures.
- `.github/workflows/ci.yml` — Ubuntu/Windows/macOS matrix.
- `scripts/package_skill.py` — rebuilds `code2vid.skill`.
- 10 rendered demos; `benchmarks/` — 22 tasks, rubric, harness, measured results.

### Fixed
- Frames were deleted on ffmpeg failure while the error message claimed they were kept.
- `probe_duration` ignored its `ffmpeg` argument and never requested `codec_type`.
- Audio was hard-cut at the video end (audible click); now faded out by default.
- Video output was `yuvj420p` (full-range) instead of `yuv420p`; now converted to limited-range
  BT.709.
- Contact-sheet font was Windows-only; now falls back across platforms.
- No bounds validation on width/height/fps/crf/duration (a typo could OOM or run for hours).
- JS exceptions were silently ignored and reported as `OK`.
- Two round-trips per frame (`seek` + `rAF`) collapsed into one.

### Changed
- `--scale` default for stills remains 2; video remains scale 1.
- `--crf`, `--preset`, `--frame-quality`, `--frame-format`, `--supersample`, `--motion-blur`,
  `--workers` now default from `--mode` when not passed explicitly.

## [1.0.0] — earlier

Initial skill: `SKILL.md`, `references/quality-playbook.md`, `references/render-recipes.md`,
`references/qa-checklist.md`, `scripts/render_html.py` (still + MP4, contact sheet, audio mux).
