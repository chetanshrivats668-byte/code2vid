# code2vid 3.0 Progress Checklist

Resume from the first unchecked item. Update this file after each stage.

## Phase 0 — Resumability artifacts
- [x] PLAN.md written
- [x] PROGRESS.md written

## Phase 1 — Footage-editing engine
- [x] scripts/media_analyze.py
- [x] scripts/timeline.py
- [x] scripts/render_timeline.py
- [x] scripts/color_tools.py
- [x] scripts/audio_tools.py
- [x] scripts/subtitles.py
- [x] scripts/inspect_video.py
- [x] smoke-test every new script on generated fixtures
  (verified: 2-clip crossfade + text overlay + audio mix + subtitle burn-in render;
   media_analyze, color charts, audio waveform, inspect_video all run)

## Phase 2 — Component & 3D upgrades
- [x] timeline.js easings + helpers (elastic/back/circ/quart, anticipate, overshoot, spring, criticallyDamped)
- [x] transitions.js extended catalog (whip, zoom, light, morph added)
- [x] camera.js full rig (dolly/truck/pedestal/pan/tilt/orbit/crane/follow, rackFocus, parallax, focal, fovScale)
- [x] physics.js extended (drag, pendulum, collide)
- [x] vendored Three.js r170 + RoomEnvironment + GLTFLoader (assets/vendor/, MIT license included)
- [x] 3D template smoke render (turntable, logo-reveal, exploded-view, flyby verified visually; gltf-viewer template written)

## Phase 3 — Knowledge library
- [x] knowledge/ numbered deep-dives (01-29): README index + 01,02,03,05,06,07,08,13,15,16,19,20,21,22,23,25,27 (remaining numbers mapped to upgraded references/ docs in the index)
- [x] knowledge/genres/ 15 domain guides (01-15)
- [x] upgrade overlapping references/ docs in place (index maps 04,09-12,14,17-18,24,26,28,29 to references/)

## Phase 4 — SKILL.md upgrade
- [x] routing, engines, 12-stage pipeline, modes, matrix, output contract

## Phase 5 — Benchmarks
- [x] 12 benchmark scenes implemented (7 new scene HTML + 2 existing 3D templates + 3 timeline projects)
- [x] 12 benchmark videos rendered + verified (12/12 ok, results/run-*.json)
- [x] tasks.json updated, results recorded (benchmarks/videos/README.md + results/)

## Phase 6 — Showcase
- [x] showcase/index.html + manifest.json (+ manifest.js for file:// use, build_manifest.py)

## Phase 7 — Tests & CI
- [x] new tests written and passing (tests/test_timeline.py: 30 tests; full suite 72/72 OK)
- [x] CI updated (compile all scripts + timeline smoke render)

## Phase 8 — Repo hygiene & packaging
- [x] LICENSE (MIT), SECURITY.md, CONTRIBUTING.md
- [x] CHANGELOG 3.0.0, README, .gitignore, requirements.txt (numpy)
- [x] code2vid.skill repacked (130 files, 483 KB)

## Phase 9 — Final verification
- [x] full test suite green (72 tests, 115.8 s)
- [x] all rendered outputs ffprobe-verified (12/12 benchmark videos, quality-report.json)
- [x] inspection frames reviewed (contact sheets for B02, B06, B11, B12 + 3D templates)
- [x] quality/render reports written (benchmarks/videos/results/quality-report.json + run-*.json)
