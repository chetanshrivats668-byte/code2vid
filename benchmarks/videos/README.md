# Benchmark Videos (spec §34)

Twelve real, rendered benchmark videos covering both engines. All assets are
original/procedural (ffmpeg lavfi sources + Python-synthesized audio) — no
external media, no licensing questions, fully reproducible.

## Run

```powershell
python benchmarks\videos\render_videos.py              # all 12 (balanced)
python benchmarks\videos\render_videos.py --mode fast  # quick pass
python benchmarks\videos\render_videos.py --only B01 B09
```

Outputs: `results/output/<id>-<name>.mp4`, `results/previews/<id>-sheet.jpg`,
`results/run-<timestamp>.json` (measured timings, sizes, verification).

## The 12 benchmarks

| ID | Benchmark | Engine | Canvas | Duration | Source |
|---|---|---|---|---|---|
| B01 | Premium cinematic wristwatch ad | scene (3D) | 1080x1920 | 6 s | `assets/three/turntable.html` |
| B02 | Futuristic technology product launch | scene | 1920x1080 | 8 s | `scenes/tech-launch.html` |
| B03 | Documentary-style sequence | timeline | 1920x1080 | 10 s | `projects/documentary.json` |
| B04 | Kinetic typography | scene | 1080x1920 | 6 s | `scenes/kinetic-type.html` |
| B05 | Animated scientific explanation | scene | 1920x1080 | 8 s | `scenes/scientific.html` |
| B06 | Gaming-style montage (authorized assets) | timeline | 1920x1080 | 8 s | `projects/montage.json` |
| B07 | Beat-synchronized music visualization | scene | 1080x1080 | 8 s | `scenes/beat-viz.html` |
| B08 | Educational explainer | scene | 1920x1080 | 10 s | `scenes/explainer.html` |
| B09 | Cinematic 3D spaceship sequence | scene (3D) | 1920x1080 | 8 s | `assets/three/flyby.html` |
| B10 | Premium smartphone advertisement | scene | 1080x1920 | 6 s | `scenes/smartphone-ad.html` |
| B11 | Multi-track footage-editing demo | timeline | 1920x1080 | 12 s | `projects/multitrack.json` |
| B12 | Animated infographic | scene | 1920x1080 | 8 s | `scenes/infographic.html` |

Aspect ratios covered: 16:9, 9:16, 1:1. Durations: 6-12 s. Engines: 9 scene
(2 of them Three.js 3D), 3 timeline edits.

## Procedural assets

`make_footage.py` generates everything the timeline benchmarks need:

- `assets/footage/doc-a.mp4` (gradients drift), `doc-b.mp4` (mandelbrot),
  `doc-c.mp4` (life) — 6 s, 1920x1080, 30 fps
- `assets/footage/game-a/b/c.mp4` — hue-shifted test patterns, 4 s
- `assets/audio/beat-120.wav` — synthesized 120 BPM kick/hat/bass
- `assets/audio/pad.wav` — synthesized two-note pad

## Measured results

See `results/run-*.json` for the latest run (machine, timings, bytes, ffprobe
verification per benchmark). Numbers are recorded from the renderer metadata and
ffprobe only — nothing is estimated.

## Honest notes

- The "footage" is procedural (generated), not camera-captured; the timeline
  benchmarks demonstrate the editing engine, not real-world footage handling.
- B06 uses test-pattern clips as stand-ins for gameplay; the editing technique
  (fast cuts, speed ramps, slide transitions, callouts, beat sync) is real.
- B12's data is illustrative and labelled as such in the video.
- Re-render any benchmark at higher quality with `--mode professional` or
  `--mode extreme` (slower; supersampling + motion blur on scene renders).
