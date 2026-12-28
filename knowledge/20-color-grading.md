# 20 — Colour Correction and Grading

**Objective.** Fix exposure, white balance and shot-to-shot consistency first
(correction), then apply a deliberate look (grading) — with objective checks
instead of guesswork.

## Theory

**Correction** makes shots technically neutral and consistent: exposure, white
balance, contrast, saturation. **Grading** is creative: a look that serves the
story (warm luxury, cool tech, filmic contrast). Doing them in the wrong order
means grading a broken image. Shot matching is correction across cuts: the eye
notices a colour jump at a cut more than a slightly off overall look.

## Selection criteria

| Symptom | Correction | Tool |
|---|---|---|
| Too dark / too bright | exposure | `eq=brightness` ±0.05-0.2 |
| Flat contrast | contrast | `eq=contrast` 1.05-1.25 |
| Colour cast (warm/cool) | white balance | `colorbalance` rm/bm ±0.05-0.15 |
| Oversaturated | saturation | `eq=saturation` 0.85-0.95 |
| Mismatched shots | shot match | `color_tools.py match` |
| Look (film, luxury, tech) | grade | `curves`, `lut3d`, `colorbalance` |
| Grain / texture | finish | `noise` 2-4% |

## Inputs

The media analysis report, the colour charts (`color_tools.py`), the timeline
clips, and the target look (reference frames or a style preset).

## Math

- Lift/gamma/gain: shadows/midtones/highlights offsets; `curves` control points
  `(0,0) (0.25,0.22) (0.75,0.78) (1,1)` for a gentle S-curve.
- Shot match: target = median of shots; `brightness += (target_luma − luma) × 1.2`,
  `contrast = target_std / std`, `saturation = target_sat / sat`.
- LUT: 3D lookup `out = LUT(in)`; apply after correction, before grain.
- Histogram: 256 bins; clipping = bins at 0/255; contrast = spread of the curve.

## Workflow

1. Run `media_analyze.py` and `color_tools.py analyze --charts` on each shot.
2. Correct exposure and white balance per shot (small `eq`/`colorbalance` values).
3. Match shots: `color_tools.py match --input a.mp4 --input b.mp4` → apply the
   suggested `eq`/`colorbalance` chains as clip `effects`.
4. Apply the creative look (curves/LUT) consistently across the piece.
5. Add grain/vignette as finish; re-check charts.
6. Inspect frames at each cut: no visible colour jump.

## Code

```powershell
python scripts\color_tools.py analyze --input shot1.mp4 --charts charts\shot1
python scripts\color_tools.py match --input shot1.mp4 --input shot2.mp4 --out match.json
```

```json
{"id": "c1", "source": "shot1.mp4", "start": 0, "duration": 4,
 "effects": [
   {"type": "eq", "params": {"brightness": 0.04, "contrast": 1.08, "saturation": 1.05}},
   {"type": "colorbalance", "params": {"rm": 0.03, "bm": -0.04}},
   {"type": "curves", "params": {"master": [[0, 0], [0.25, 0.22], [0.75, 0.78], [1, 1]]}},
   {"type": "noise", "params": {"strength": 6}}
 ]}
```

## Parameters

- `eq`: brightness ±0.05-0.2, contrast 1.05-1.25, saturation 0.85-1.15, gamma 0.95-1.1.
- `colorbalance`: ±0.05-0.15 per channel; larger values look like a cast.
- Curves S-curve: lift shadows 0.02-0.04, pull highlights 0.02-0.04.
- Grain: 2-4% (`noise` strength 4-8); vignette angle 0.4-0.6.
- LUT: one look per piece; never stack two creative LUTs.

## Best practices

- Correct first, grade second; match shots before adding a look.
- Keep grades subtle: if the viewer notices the grade before the subject, it is too much.
- Use the same look across the piece; vary only exposure for mood.
- Verify with charts after every change; do not trust memory of the previous frame.

## Amateur mistakes

- Applying the same cinematic LUT to every clip regardless of exposure.
- Grading clipped footage harder instead of accepting the limit.
- Different looks on adjacent shots (colour jump at the cut).
- Over-saturating skin tones; crushing shadows to "add contrast".
- Claiming lost detail can be recovered.

## Failure detection

- Histogram flat-lines at 0/255 after the grade.
- Waveform shows a colour cast (R/G/B bands offset).
- Contact sheet shows a visible colour jump at a cut.
- Skin tones look orange/green; whites look blue/yellow.

## Corrections

| Problem | Fix |
|---|---|
| Colour jump at cut | run `color_tools.py match`; apply suggested eq |
| Cast | `colorbalance` rm/bm ±0.05; re-check parade |
| Crushed shadows | lower contrast, lift gamma 1.05-1.1 |
| Clipped highlights | reduce brightness/contrast; accept the limit |
| Over-graded | reduce saturation/contrast 20-30%; compare to neutral |

## Checklist

- [ ] Exposure and white balance corrected per shot
- [ ] Shots matched (charts compared)
- [ ] One consistent look applied
- [ ] Charts re-checked after grading
- [ ] Frames at each cut inspected for colour jumps

## Acceptance criteria

Shots cut together without a visible colour jump, the look serves the brief, and
the charts show no unintended clipping or banding.

## Cross-references

`19-color-science.md`, `03-media-analysis.md`, `scripts/color_tools.py`,
`06-timeline-engine.md` (effects), `references/design/color.md`.

## Sources

- FFmpeg `eq`, `curves`, `colorbalance`, `lut3d`, `noise`, `vignette`
  (ffmpeg.org/ffmpeg-filters.html).
- code2vid `scripts/color_tools.py`; `references/design/color.md`.
