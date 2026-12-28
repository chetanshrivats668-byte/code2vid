# code2vid 3.0 Upgrade Plan

This plan upgrades code2vid from a code-rendered scene generator into a full
professional video-editing and visual-creation skill. It preserves every working
v2.0.0 feature (renderer, QA, components, styles, tests, benchmarks) and adds the
missing editing intelligence, footage pipeline, knowledge library and verification.

Progress is tracked in `PROGRESS.md`. If a session is interrupted, resume from the
first unchecked item there.

## Recorded assumptions

1. **License = MIT** (README previously said "not yet specified").
2. **Quality modes:** `FAST / BALANCED / PRO / EXTREME` are accepted as aliases of the
   existing tested modes `fast / balanced / professional / cinematic`. No breaking change.
3. **Numbered knowledge docs live in `knowledge/`** (01-29) so existing cross-links in
   `references/` stay valid. `references/` remains the operational layer.
4. **Dependencies:** no new mandatory pip packages. `numpy` (already installed) is added
   to `requirements.txt` because the analysis tools use it. Three.js is vendored under
   `assets/vendor/` (MIT) so 3D scenes render offline behind the network-blocking renderer.
5. **Benchmark renders** use `balanced` defaults (6-12 s each); PRO/EXTREME re-render
   commands are documented per benchmark.
6. **Fair A/B (§35):** harness + rubric + blind-scoring protocol are implemented and
   documented; actual blind human scoring is left to the user and marked as pending.
7. **code23d:** not present on this machine; integration is an optional documented
   convention (GLB/glTF/OBJ + PBR textures via `--asset-root`), not a dependency.

## Phases

### Phase 0 — Resumability artifacts
- `PLAN.md` (this file) and `PROGRESS.md` (checklist).

### Phase 1 — Footage-editing engine (new scripts)
1. `scripts/media_analyze.py` — Stage-2 media analysis: ffprobe streams, VFR detection,
   EBU R128 loudness, black/freeze/silence detection, scene boundaries, luma/color stats,
   sharpness estimate, scene thumbnails + contact sheet, JSON report.
2. `scripts/timeline.py` — timeline engine library + CLI: JSON project schema, frame/time
   math, validation (gaps, overlaps, drift, missing sources), trim/split/duplicate/move/speed.
3. `scripts/render_timeline.py` — timeline JSON -> ffmpeg filtergraph -> MP4/WebM/MOV/
   PNG-seq/GIF; multi-track video/audio/image/text; transitions; ducking; loudnorm;
   export profiles; ffprobe verification.
4. `scripts/color_tools.py` — histogram/waveform/RGB parade, shot-match suggestions,
   LUT application, grading presets.
5. `scripts/audio_tools.py` — loudness vs platform targets, ducking, EQ/comp/limiter
   chains, clipping/silence detection, waveform preview.
6. `scripts/subtitles.py` — SRT/VTT parse/validate/shift/rescale -> ASS burn-in,
   reading-speed and safe-area checks.
7. `scripts/inspect_video.py` — footage-side QA: contact sheet, keyframes, black/freeze
   scan, flicker/jitter metrics, close-up crops, loudness summary.

### Phase 2 — Component & 3D upgrades
- `timeline.js`: elastic/back/damped-spring easings, anticipation/overshoot helpers.
- `transitions.js`: whip-pan, zoom/radial, morph-shape, light-leak, speed-ramp.
- `camera.js`: full rig (dolly/truck/pedestal/pan/tilt/orbit/crane/follow, rack focus,
  parallax layers, FOV helper).
- `physics.js`: friction/drag, pendulum, restitution collisions.
- Vendored Three.js + `assets/three/` templates (turntable, stage, exploded view,
  logo reveal, flyby) rendered through the existing `render_html.py`.

### Phase 3 — Knowledge library (16-section format)
- `knowledge/01-29` numbered deep-dives (new docs complete; mapped topics upgraded in
  place in `references/` and indexed).
- `knowledge/genres/` — 15 domain guides (§21).

### Phase 4 — SKILL.md upgrade
- Task routing (original vs footage edit vs hybrid), engine selection, 12-stage pipeline,
  quality-mode aliases, per-genre reference matrix, environment diagnostics, output
  contract, agent compatibility.

### Phase 5 — Real benchmarks (§34)
- Implement and render the 12 required benchmark videos; update `tasks.json`; record
  honest measured results.

### Phase 6 — Showcase (§36)
- `showcase/index.html` + `manifest.json` reading real render reports.

### Phase 7 — Tests & CI (§37)
- New unit/integration tests for timeline math, easing, subtitles, media analysis,
  timeline render smoke, export verification, error handling, determinism.

### Phase 8 — Repo hygiene & packaging
- `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, `.gitignore`, CHANGELOG 3.0.0, README,
  repack `code2vid.skill`.

### Phase 9 — Final verification
- Full test suite, ffprobe verification of every rendered benchmark, inspection of
  contact sheets/key frames, quality/render reports, close out `PROGRESS.md`.
