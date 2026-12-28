# Contributing to code2vid

## Ground rules

- **No generative models.** Every visual is produced by code you can read and
  re-run. Do not add image/video generation APIs.
- **Determinism.** Scenes are pure functions of time (`window.__seek(ms)`);
  randomness is seeded; no wall-clock time in renders.
- **No new mandatory dependencies** unless they are small, local and clearly
  justified. Current runtime: Python 3.9+, playwright, pillow, numpy (analysis
  tools), ffmpeg/ffprobe on PATH.
- **Preserve working features.** The 42 original tests and the 30 timeline tests
  must stay green.

## Layout

```
SKILL.md            agent entry point (routing, workflows, reference map)
knowledge/          professional editing deep-dives (16-section format) + genres/
references/         operational docs + design craft guides
scripts/            renderers, QA, analysis, timeline, subtitles, packaging
assets/             components, styles, 3D templates, vendored Three.js
presets/            export profiles
benchmarks/         prompt tasks + the 12 rendered benchmark videos
showcase/           local gallery (build_manifest.py -> index.html)
tests/              unittest suite
```

## Adding a knowledge document

Follow the 16-section format used in `knowledge/` (objective, theory, selection
criteria, inputs, math, workflow, code, parameters, best practices, amateur
mistakes, failure detection, corrections, checklist, acceptance criteria,
cross-references, sources). Code examples must run against the real scripts.

## Adding a component or template

- Components live in `assets/components/` and attach to `C2V.*`; they must be
  dependency-free, seeded and pure functions of time.
- 3D templates live in `assets/three/` and must follow the scene contract
  (`window.__seek`, `window.__ready`, exact viewport).

## Testing

```powershell
python -m unittest discover -s tests -v
```

Add tests for new behaviour: timeline math, validation codes, subtitle parsing,
renderer smoke renders, error handling. Integration tests skip cleanly when
ffmpeg is missing.

## Benchmarks

```powershell
python benchmarks\videos\render_videos.py --mode fast   # quick pass
python showcase\build_manifest.py                       # refresh the showcase
```

Never fabricate benchmark numbers; every value comes from render metadata or
ffprobe.

## Pull requests

- One concern per PR; describe what changed and how you verified it.
- Run the full test suite and a smoke render before submitting.
- Update `CHANGELOG.md` under `[Unreleased]`.
