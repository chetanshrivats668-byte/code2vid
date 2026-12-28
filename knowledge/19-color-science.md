# 19 — Colour Science

**Objective.** Understand the colour pipeline well enough to avoid washed-out
exports, wrong gamma, clipped highlights and crushed shadows — and to know what
can and cannot be fixed.

## Theory

Colour is numbers plus a meaning. The same RGB triplet means different colours
under different primaries, transfer functions (gamma) and white points. Video
delivery is almost always **Rec.709 / sRGB, gamma-encoded, 8-bit 4:2:0**; HDR is
**PQ or HLG** with 10-bit and wide gamut (Rec.2020). Mixing spaces without
conversion produces the classic "milky" or "crushed" look.

| Space | Primaries | Transfer | Use |
|---|---|---|---|
| sRGB | Rec.709 | ~2.2 gamma | web, images, browser rendering |
| Rec.709 | Rec.709 | BT.709 OETF | HD video delivery (SDR) |
| Linear light | Rec.709 | none (linear) | compositing, blur, scaling, lighting math |
| Rec.2020 / PQ | wide | PQ (ST 2084) | HDR10 |
| Rec.2020 / HLG | wide | HLG | broadcast HDR |

## Selection criteria

- SDR web/video: author and deliver in sRGB/Rec.709; do not convert to linear
  unless you are doing light math (blur, glow, blending).
- HDR: only when the platform and the source support it; otherwise deliver SDR.
- LUTs: 3D LUTs expect a specific input space (usually Rec.709); applying a LUT
  to the wrong space shifts colour.

## Inputs

Source colour metadata (`color_space`, `color_transfer`, `color_primaries` from
`media_analyze.py`), the delivery target, and the grading tools.

## Math

- Luma (Rec.709): `Y = 0.2126R + 0.7152G + 0.0722B` (linear light).
- Gamma encode: `V = Y^(1/2.2)` (approx); decode: `Y = V^2.2`.
- Chroma subsampling 4:2:0: chroma at half resolution — fine for delivery, bad
  for keying/compositing (use 4:4:4 intermediates).
- Tone mapping: compress HDR to SDR with a curve (ACES filmic, Reinhard);
  highlights roll off instead of clipping.
- Bit depth: 8-bit = 256 levels; banding appears in smooth gradients — add grain
  or dither, or work in 10-bit.

## Workflow

1. Read the source metadata; note the space and bit depth.
2. Keep the pipeline in one space (sRGB/Rec.709) from scene to export.
3. Do light math (blur, glow, blend) in linear light when it matters; the
   renderer handles sRGB output.
4. Grade in 8-bit only after exposure is right; use 10-bit intermediates for
   heavy grades.
5. Verify the export: `ffprobe` colour metadata + histogram/waveform
   (`color_tools.py`).

## Code

```powershell
# inspect colour metadata
python scripts\media_analyze.py --input clip.mp4 --out analysis.json
# charts for a frame
python scripts\color_tools.py charts --input frame.png --out charts
```

```js
// linear-light blend in a scene (canvas): decode, blend, encode
const lin = (v) => Math.pow(v / 255, 2.2);
const enc = (v) => Math.round(Math.pow(v, 1 / 2.2) * 255);
```

## Parameters

- Delivery: `yuv420p`, `-color_primaries bt709 -color_trc bt709 -colorspace bt709`
  (the renderer sets limited-range BT.709 for video).
- Grain to hide banding: 2-4% (scene renderer `grain` component).
- CRF for dark gradients: 14-16 (lower = cleaner).

## Best practices

- Never grade before exposure and white balance are right.
- Keep one colour space end to end; document it.
- Use 10-bit intermediates for heavy keys/grades; deliver 8-bit SDR unless HDR is requested.
- Check the waveform: highlights should not flat-line at 100% unless intended.

## Amateur mistakes

- Double gamma (decode twice → washed out; encode twice → crushed).
- Applying a Rec.709 LUT to log or HDR footage.
- Claiming clipped highlights can be "recovered" — they cannot.
- Judging colour on an uncalibrated display without charts.

## Failure detection

- Histogram flat-lines at 0 or 255 (clipping).
- Waveform shows the whole image squeezed into a narrow band (low contrast).
- Colours look milky (gamma too high) or muddy (gamma too low).
- Banding rings in gradients (8-bit + low CRF + no grain).

## Corrections

| Problem | Fix |
|---|---|
| Milky/washed | check for double gamma decode; restore contrast |
| Crushed blacks | lift gamma slightly; check levels |
| Clipped highlights | reduce exposure/contrast; accept the limit |
| Banding | add 2-4% grain, more gradient stops, CRF 14-16 |
| Wrong colour after LUT | confirm the LUT's input space |

## Checklist

- [ ] Source space and bit depth recorded
- [ ] Pipeline stays in one space
- [ ] Export metadata verified with ffprobe
- [ ] Histogram/waveform checked for clipping and banding

## Acceptance criteria

The exported file's colours match the graded reference on a calibrated display,
with no clipping, banding or gamma shift.

## Cross-references

`20-color-grading.md`, `03-media-analysis.md`, `scripts/color_tools.py`,
`references/design/color.md`.

## Sources

- ITU-R BT.709 (primaries, OETF); IEC 61966-2-1 (sRGB); ITU-R BT.2100 (HDR).
- FFmpeg colour options (`-color_primaries`, `-color_trc`, `-colorspace`).
