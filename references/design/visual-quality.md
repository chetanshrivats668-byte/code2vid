# Visual Quality Assessment

Two layers: **objective** (a machine can prove it) and **subjective** (only eyes can judge).
Run the objective layer every time; do the subjective layer whenever you can see the image.

## Objective layer — `scripts/qa_check.py`

```powershell
python scripts\qa_check.py --html poster.html --width 1080 --height 1350 --out poster.png
python scripts\qa_check.py --html teaser.html --width 1080 --height 1920 --duration 6 --out teaser.mp4
```

It checks: text off-canvas, text clipped by its box, text too small, text overlapping, 9:16 safe
area, measured contrast, blank frames, frozen frames, "nothing moves", determinism (same time
rendered twice), JS errors, missing assets, blocked network, output dimensions, duration, fps,
codec, pixel format, audio stream.

Severity: **P0** blocking (exit 1), **P1** should fix, **P2** nice to have. `--strict` fails on P1.

## Subjective layer — look at the pixels

1. Open the PNG (and the contact sheet / key frames for video) with the image tool.
2. Squint / view at 25%: is there one obvious focal point and a clear reading order?
3. Check every text string: verbatim, not clipped, no widows, readable at 250 px wide.
4. Check spacing: are gaps, radii and alignments consistent? Anything 2 px off?
5. Check finish: grain, vignette, shadows, no banding.
6. Ask: "If this appeared next to professional work, what reads as auto-generated?" Name the
   weakest element and fix it.

## Scoring rubric (use it to compare iterations)

| Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Hierarchy | no focal point | weak focal point | clear focal point | decisive, obvious order |
| Typography | default/loose | 2 families, ok scale | tight tracking, deliberate breaks | editorial quality |
| Colour | garish/muddy | acceptable | 60-30-10, one accent | palette derived from subject |
| Depth/finish | flat | one shadow | layered shadows + grain | dimensional, premium |
| Motion | linear, all at once | some easing | staggered, eased, held end | one hero move, perfect timing |
| Craft detail | generic | one specific detail | content-specific details | nothing generic anywhere |

Target: >= 2 on every dimension, >= 3 on hierarchy and typography.

## Bounded correction loop

1. Render a draft.
2. Run `qa_check.py`; fix every P0, then the highest-impact P1.
3. Look at the pixels; list concrete defects ("subhead overlaps orb at 1080x1350 -> move orb up 60px").
4. Fix the highest-impact defect, re-render, re-check the whole frame (fixes cause regressions).
5. Stop when no P0/P1 remains, or after **3 passes** if improvement has plateaued.
6. Report remaining weaknesses honestly.

## When vision is unavailable

- Rely on `qa_check.py` (layout, contrast, blank/frozen, determinism, file specs).
- State explicitly: "Automated checks passed; the output was not visually inspected."
- Never claim a piece is "verified" or "polished" without having looked at it.

## Common defects -> fixes

| Defect | Fix |
|---|---|
| looks like a slide | one hero 2x bigger, overlap layers, add glow + grain |
| text clipped | cut 20-30% of the copy, explicit line breaks, next size down |
| muddy colour | 3-5 colours, 60-30-10, near-black/off-white, one accent |
| unreadable text | plate/scrim behind it, raise luminance, add contrast |
| flat/cheap | grain 2-4%, radial glow, layered shadows, rim highlight |
| robotic motion | easing table, stagger 40-120 ms, slow ambient drift, hold end |
| stutter | 60 fps for fast moves, shorter travel, motion blur |
| blank/flicker frames | drive everything from `__seek`, seed RNG, await assets |
| banding | more gradient stops, grain, CRF 14-16 |
| blurry output | render at target size (2x stills), no root scale |
| weak end frame | hold >= 1.2 s, end on logo + CTA |
| overcrowded | delete until 3 levels remain |

## Checklist

- [ ] `qa_check.py` exits 0 (no P0).
- [ ] Pixels inspected (or the limitation stated).
- [ ] Rubric >= 2 on every dimension.
- [ ] Iteration log written (v1/v2/v3 with what changed).
- [ ] Final reply states what was verified and what remains.
