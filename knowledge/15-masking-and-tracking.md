# 15 — Masking and Tracking

**Objective.** Isolate parts of an image and follow them over time: masks, keys,
tracking and screen replacement — with honest limits about what code2vid can and
cannot do without dedicated VFX tools.

## Theory

A mask is a shape that limits where an effect applies. A key is a mask derived
from colour or luminance. Tracking estimates a target's motion across frames so
an overlay follows it. All three are compositing primitives; the hard part is
edge quality and temporal stability.

## Selection criteria

| Task | Approach | Tool | Honest limit |
|---|---|---|---|
| Shape reveal / wipe | animated clip-path or mask | CSS `clip-path`, SVG mask, `transitions.js` | none |
| Remove a solid background | chroma key / luma key | ffmpeg `chromakey`/`colorkey`; CSS blend | needs a clean, evenly lit background |
| Isolate a subject in footage | rotoscope / matte | manual mask keyframes (ffmpeg `maskedmerge`/`geq`) | no automatic segmentation |
| Follow a moving object | point tracking | estimate motion from frame analysis; keyframe the overlay | no built-in tracker; approximate |
| Screen replacement | planar tracking + corner pin | manual corner keyframes | not automatic |
| Background removal (AI) | optional external tool | user-provided matte (PNG sequence) | not bundled; do not claim it |

## Inputs

The source clip or image, the mask shape (path, rectangle, ellipse, colour key),
and — for tracking — the target's position over time.

## Math

- Chroma key: distance in YUV chroma from the key colour; `similarity` sets the
  threshold, `blend` softens the edge.
- Luma key: threshold on `Y = 0.2126R + 0.7152G + 0.0722B`.
- Mask feather: Gaussian blur of the mask edge (2-6 px at 1080p).
- Tracking: per-frame offset `(dx, dy)`; smooth with a 3-5 frame moving average
  to avoid jitter; interpolate between keyframes linearly or with `inOutSine`.

## Workflow

1. Decide whether the mask is graphic (shape reveal) or photographic (keying).
2. Graphic: animate `clip-path`/SVG mask with an eased curve (`08-animation-curves.md`).
3. Keying: pick the key colour, set similarity 0.08-0.15, blend 0.03-0.08,
   inspect the edge at 2x zoom, then despill if needed.
4. Tracking: sample the target position every 0.25-0.5 s, keyframe the overlay,
   smooth the path, inspect 3 frames around each keyframe.
5. Composite the result (`16-compositing.md`) and check edges on a contrasting
   background.

## Code

Chroma key in the timeline renderer:

```json
{"id": "c1", "source": "greenscreen.mp4", "start": 0, "duration": 4,
 "effects": [{"type": "chromakey", "params": {"color": "#00b140", "similarity": 0.12, "blend": 0.05}}]}
```

Shape reveal in a scene:

```js
const p = C2V.core.ease.inOutCubic(C2V.core.seg(t, 0.5, 1.3));
el.style.clipPath = `circle(${p * 150}% at 50% 50%)`;
```

Tracked overlay (keyframed position, smoothed):

```js
const keys = [[0, 120, 300], [1, 180, 290], [2, 250, 310]];   // t, x, y
function pos(t) {
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [t0, x0, y0] = keys[i - 1], [t1, x1, y1] = keys[i];
      const p = C2V.core.ease.inOutSine(C2V.core.seg(t, t0, t1));
      return [x0 + (x1 - x0) * p, y0 + (y1 - y0) * p];
    }
  }
  return keys[keys.length - 1].slice(1);
}
```

## Parameters

- Chroma similarity: 0.08-0.15; higher eats into the subject, lower leaves a halo.
- Feather: 2-4 px for graphics, 4-8 px for photographic mattes.
- Tracking keyframes: every 0.25-0.5 s; smooth over 3-5 frames.
- Mask animation: 0.4-0.8 s with `inOutCubic`.

## Best practices

- Key on a clean, evenly lit background; spill and shadows break keys.
- Inspect mask edges at 2x zoom on a contrasting background.
- Prefer graphic masks (shape reveals) over photographic keying when possible.
- Keep tracked overlays simple (dots, labels, boxes) — they hide tracking error.

## Amateur mistakes

- Claiming automatic rotoscoping or planar tracking that is not implemented.
- Hard mask edges with no feather (jagged, aliased).
- Tracking with a keyframe every frame (jitter) or every 2 s (drift).
- Keying footage with motion blur or hair (halo, holes).

## Failure detection

- Halo or fringe around the keyed subject.
- Mask edge crawls or flickers between frames.
- Overlay drifts off the target between keyframes.
- Holes in the subject where the key colour matches clothing/skin.

## Corrections

| Problem | Fix |
|---|---|
| Halo | lower similarity, raise blend, add despill (`hue`/`colorbalance`) |
| Holes | raise similarity slightly or mask the region manually |
| Jitter | smooth the track path; fewer keyframes with easing |
| Drift | add a keyframe at the drift point; check fps normalisation |
| Jagged edge | feather the mask 2-4 px |

## Checklist

- [ ] Mask type chosen (graphic vs. key) and justified
- [ ] Edge inspected at 2x zoom
- [ ] Track smoothed and checked at keyframes
- [ ] Limits stated honestly in the delivery note

## Acceptance criteria

The mask holds for the whole shot without visible crawl, halo or drift, and the
method's limits are documented.

## Cross-references

`16-compositing.md`, `17` (`references/design/shaders-vfx.md`), `06-timeline-engine.md`
(effects list), `assets/components/transitions.js`.

## Sources

- FFmpeg `chromakey`, `colorkey`, `maskedmerge`, `geq` (ffmpeg.org/ffmpeg-filters.html).
- CSS `clip-path` / SVG masks (MDN).
