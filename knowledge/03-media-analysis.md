# 03 — Media Analysis

**Objective.** Inspect user-provided footage before editing it, so every cut,
grade and audio decision is based on measured facts — not guesses. This is Stage 2
of the editing workflow and the first thing to run on any supplied media.

## Theory

Footage carries hidden constraints: variable frame rate breaks frame-accurate
cuts; clipped highlights cannot be graded back; hot audio clips; frozen frames
signal a stalled capture; low resolution limits delivery size. Measuring first
prevents the classic failure of discovering a problem after the render.

## Selection criteria

| Question | Tool | Signal |
|---|---|---|
| Can I cut frame-accurately? | ffprobe avg vs r_frame_rate | `vfr_suspected` |
| Is exposure usable? | sampled luma stats | `luma_mean`, `clipped_high_pct`, `clipped_low_pct` |
| Is colour consistent? | sampled RGB / temp hint | `mean_rgb`, `color_temp_hint` |
| Is the audio deliverable? | EBU R128 | `integrated_lufs`, `true_peak_dbtp` |
| Where are the scene breaks? | scene detection | `scene_changes[].time` |
| Are there dead spots? | blackdetect / freezedetect / silencedetect | segment lists |
| Is motion smooth? | frame-difference series | `duplicate_frames_pct`, `luma_flicker_index` |
| Is it sharp enough? | edge energy | `sharpness_edge_energy` |

## Inputs

One local video or audio file. Requires ffmpeg + ffprobe; Pillow + numpy enable
frame statistics, contact sheets and the frame-difference series.

## Math

- VFR heuristic: `|avg_frame_rate − r_frame_rate| / r_frame_rate > 0.01`.
- Luma: `Y = 0.2126R + 0.7152G + 0.0722B`; clipping = pixels ≥ 250 or ≤ 5.
- Frame difference: mean |frame[i] − frame[i−1]| on a 64×36 grey decode;
  duplicates = diff < 0.5; flicker = mean |Δ² luma| (second difference).
- Loudness: EBU R128 integrated LUFS + true peak (ffmpeg `ebur128=peak=true`).

## Workflow

1. Run `media_analyze.py` with a contact sheet and thumbnails.
2. Read the issues list; fix blockers (VFR, missing audio) before creative work.
3. Inspect the contact sheet visually: composition, exposure, colour, subject.
4. Use `scene_changes` as candidate cut points; verify each on the sheet.
5. Use `black_segments` / `freeze_segments` / `silence_segments` to trim dead air.
6. Feed the numbers into the grade (`20-color-grading.md`) and audio plan (`21-audio-mixing.md`).

## Code

```powershell
python scripts\media_analyze.py --input footage.mp4 --out analysis.json `
  --contact-sheet footage-sheet.jpg --thumbs-dir thumbs --samples 8
```

```python
import json
report = json.load(open("analysis.json"))
v = report["facts"]["video"]
if v["vfr_suspected"]:
    print("normalize fps in the timeline renderer before cutting")
for seg in report["analysis"]["black_segments"]:
    print("black", seg["start"], seg["end"])
```

## Parameters

- `--samples 8` for a quick pass; 12-16 for long or uneven footage.
- `--scene-threshold 0.3` default; 0.2 finds softer cuts, 0.45 only hard cuts.
- Contact sheet: 8 frames is enough to judge exposure and colour; use key frames
  at full resolution for detail checks.

## Best practices

- Always look at the contact sheet yourself; numbers do not show composition.
- Treat scene-change times as candidates, not cuts — verify on frames.
- Record the analysis path in the project so the edit is reproducible.
- Do not claim semantic understanding (who/what is in the shot) from statistics;
  only describe what you actually saw in the frames.

## Amateur mistakes

- Cutting VFR phone footage without normalising fps (audio drifts, cuts land late).
- Grading clipped footage harder instead of accepting the limit.
- Ignoring silence segments, leaving dead air in the first seconds.
- Trusting a single sampled frame for exposure on footage with auto-exposure.

## Failure detection

- `W_VFR` in issues → frame-accurate cuts will drift.
- `W_CLIPPED_HIGHLIGHTS` > 2% → detail is gone; reduce contrast, do not push.
- `W_FREEZE_SEGMENTS` → stalled capture or a still image in a video container.
- `W_LOUD` / `W_PEAK` → audio will clip or be normalised down by the platform.
- `W_DUPLICATE_FRAMES` > 25% → low source fps or a broken capture.

## Corrections

| Issue | Fix |
|---|---|
| VFR | timeline renderer normalises to the project fps (`fps=<fps>` per clip) |
| Clipped highlights | lower exposure/contrast; never claim recovery |
| Crushed shadows | lift gamma slightly (`eq=gamma=1.08`) |
| Hot audio | `loudnorm` to the platform target; limit to −1 dBTP |
| Frozen frames | cut or replace the segment |
| Flicker | `deflicker` effect on the clip; re-shoot with locked exposure |
| Low resolution | deliver at native size; do not upscale and call it HD |

## Checklist

- [ ] Analysis JSON + contact sheet generated and inspected
- [ ] VFR, resolution, fps, audio channels recorded
- [ ] Exposure/colour issues noted with numbers
- [ ] Scene-change candidates listed
- [ ] Dead air (black/freeze/silence) located
- [ ] Findings carried into the timeline and grade plan

## Acceptance criteria

Every clip in the timeline has a measured reason for its in/out points, and no
known blocker (VFR, clipping, missing audio) is left unaddressed.

## Cross-references

`06-timeline-engine.md`, `20-color-grading.md`, `21-audio-mixing.md`,
`25-temporal-consistency.md`, `scripts/media_analyze.py`, `scripts/inspect_video.py`.

## Sources

- FFmpeg filters: `blackdetect`, `freezedetect`, `silencedetect`, `ebur128`,
  `select='gt(scene,…)'` (ffmpeg.org/ffmpeg-filters.html).
- ITU-R BT.709 luma coefficients; EBU R128 loudness (see `19-color-science.md`, `21-audio-mixing.md`).
