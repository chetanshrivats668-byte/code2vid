# 16 — Compositing

**Objective.** Layer images, video, text and graphics correctly: alpha handling,
blend modes, colour-space consistency and edge quality — so composites look
seamless instead of pasted.

## Theory

Compositing is stacking layers with transparency. The two failure modes are
technical (wrong alpha, gamma-shifted colours, halos) and artistic (layers that
do not belong together: mismatched light, grain, sharpness). A composite works
when the viewer cannot tell where one layer ends and the next begins.

## Selection criteria

| Need | Layer type | Engine |
|---|---|---|
| Footage + title + logo | video + text + image tracks | timeline renderer |
| Graphic over footage | image/graphics track with alpha | timeline renderer |
| Complex animated overlay | HTML scene rendered to WebM with alpha | scene renderer (`--transparent`) then timeline |
| Blend modes (screen, multiply) | CSS `mix-blend-mode` in a scene | scene renderer |
| Picture-in-picture | overlay track with `transform.scale` | timeline renderer |

## Inputs

Base layer, overlay layers with alpha (PNG/WebM VP9 alpha), positions, opacity,
fade timings, and the target colour space (sRGB / Rec.709).

## Math

- Alpha over: `out = src·α + dst·(1−α)` (premultiplied in the renderer).
- Opacity: multiply alpha by `opacity` (`colorchannelmixer=aa=`).
- Fade: alpha ramp `fade=t=in:st=0:d=…:alpha=1`.
- Blend modes (CSS): `screen` brightens, `multiply` darkens, `overlay` adds contrast.
- Gamma: composite in the same space; do not mix linear and sRGB layers.

## Workflow

1. Order layers bottom → top: footage, graphics, text, logo, subtitles.
2. Give every overlay a fade in/out (0.2-0.4 s) unless it is a hard cut-in.
3. Match the overlay's light direction, grain and sharpness to the base.
4. Check edges on a contrasting background at 2x zoom.
5. Verify alpha: transparent WebM for motion graphics, PNG for stills.
6. Inspect the composite at 25/50/75% of each overlay's life.

## Code

Timeline overlay (logo bottom-right, 60% opacity, fades):

```json
{"id": "logo", "source": "logo.png", "start": 0.5, "duration": 5.0,
 "opacity": 0.6, "fade_in": 0.3, "fade_out": 0.4,
 "transform": {"anchor": "bottom-right", "x": -40, "y": -40, "scale": 0.5}}
```

Transparent motion graphic (scene renderer → WebM alpha → timeline):

```powershell
python scripts\render_html.py --html lower-third.html --out lower-third.webm `
  --width 1920 --height 1080 --fps 30 --duration 4 --transparent
```

CSS blend mode in a scene:

```css
.glow { mix-blend-mode: screen; opacity: 0.8; }
.grain { mix-blend-mode: overlay; opacity: 0.06; }
```

## Parameters

- Overlay fades: 0.2-0.4 s in, 0.3-0.5 s out.
- Logo opacity on footage: 0.6-0.9; never 100% white on bright footage.
- Grain on overlays: 2-4% to match footage grain.
- Safe margins for overlays: 5-8% of the frame.

## Best practices

- Composite in one colour space; keep sRGB/Rec.709 consistent end to end.
- Match grain and sharpness: a crisp logo on grainy footage looks pasted.
- Use alpha-aware formats (PNG, WebM VP9 alpha) — never key a black background.
- Keep overlays inside safe areas; check 9:16 (top 12%, bottom 25%, right 6%).

## Amateur mistakes

- Overlays with a black box instead of real alpha.
- 100% opacity logos over busy footage (unreadable).
- Mixing gamma spaces (washed-out or crushed overlays).
- Overlays that pop in with no fade.
- Too many simultaneous layers (visual noise).

## Failure detection

- Visible rectangle around an overlay (alpha missing).
- Halo or dark fringe on keyed edges.
- Overlay brightness differs from the base (gamma mismatch).
- Overlay covers the subject or leaves the safe area.
- Contact sheet shows an overlay appearing/disappearing abruptly.

## Corrections

| Problem | Fix |
|---|---|
| Black box | export with alpha (`--transparent`, PNG) |
| Halo | feather the mask, despill, lower similarity |
| Gamma mismatch | re-export in sRGB; avoid double conversion |
| Pops in | add `fade_in`/`fade_out` 0.2-0.4 s |
| Cluttered | remove layers until one focal point remains |

## Checklist

- [ ] Layer order correct (footage → graphics → text → logo → subtitles)
- [ ] Every overlay has alpha and fades
- [ ] Edges checked at 2x zoom
- [ ] Grain/sharpness matched to the base
- [ ] Overlays inside safe areas

## Acceptance criteria

No visible seams, halos or boxes; the composite reads as one image, and every
overlay is legible for its full duration.

## Cross-references

`15-masking-and-tracking.md`, `06-timeline-engine.md`, `23-subtitles.md`,
`references/design/shaders-vfx.md`, `references/quality-playbook.md`.

## Sources

- Porter-Duff "over" compositing; CSS `mix-blend-mode` (MDN).
- FFmpeg `overlay`, `fade` (alpha), `colorchannelmixer` (ffmpeg.org/ffmpeg-filters.html).
