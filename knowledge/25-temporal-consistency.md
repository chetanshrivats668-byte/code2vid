# 25 — Temporal Consistency

**Objective.** Make every frame compatible with its neighbours: no flicker,
jitter, popping, duplicate frames, broken loops or unstable layouts. Video
quality is not image quality × frame count.

## Theory

The eye is far more sensitive to change between frames than to any single frame.
A perfect still that flickers reads as broken; a modest image that moves
smoothly reads as professional. Temporal defects come from non-deterministic
animation, unseeded randomness, layout that depends on wall-clock time, and
simulation state carried between frames.

## Selection criteria

| Defect | Cause | Fix |
|---|---|---|
| Flicker | random per frame, unstable exposure, z-fighting | seed randomness; lock exposure; offset coplanar surfaces |
| Jitter | sub-pixel layout, rounding, tracking noise | animate transform; round to device pixels; smooth tracks |
| Popping | element appears/disappears without fade | add fades; check `enable` windows |
| Duplicate frames | low source fps, stalled capture, wrong fps | normalise fps; check `duplicate_frames_pct` |
| Broken loop | first/last frame mismatch | make the loop function periodic (`sin`, modulo) |
| Layout shift | text reflow, font swap | fixed boxes, `document.fonts.ready`, `__ready` |
| Colour drift | auto-exposure, per-frame grading | lock exposure; grade per clip not per frame |
| Audio pops | hard cuts, no fades | 5-50 ms fades |

## Inputs

The scene code or timeline, the renderer's determinism flags, and the inspection
tools (`inspect_video.py`, `media_analyze.py`).

## Math

- Determinism: every animated value is a pure function of `t`; seeded PRNG
  (`C2V.core.rng(seed)`) for randomness.
- Loop: `f(t) = f(t + T)` — use `sin(2πt/T)` or `t % T`.
- Frame difference: `d_i = mean|frame_i − frame_{i−1}|`; duplicates `d < 0.5`.
- Flicker index: `mean|Δ² luma|`; > 1.5 suggests unstable exposure.
- Sub-pixel: round positions to integers or use `transform: translate3d`.

## Workflow

1. Write animation as pure functions of time; no `Date.now()`, no unseeded
   `Math.random()`, no `requestAnimationFrame` state.
2. Await assets (`window.__ready`) so fonts/images are ready before frame 0.
3. Render a draft; run `inspect_video.py` (flicker, duplicates, freeze, black).
4. Inspect consecutive frames around any flagged time.
5. Fix the cause (seed, fade, lock, round), re-render only the affected section.
6. For loops, compare frame 0 and the last frame; they must match.

## Code

```js
// deterministic, loop-safe motion
const rng = C2V.core.rng(42);                 // seeded once
const phase = (t) => (t % LOOP) / LOOP;       // periodic
const y = Math.sin(phase(t) * Math.PI * 2) * 20;
// fade instead of pop
el.style.opacity = String(C2V.core.ease.outCubic(C2V.core.seg(t, 1.0, 1.3)));
```

```powershell
python scripts\inspect_video.py --input draft.mp4 --contact-sheet sheet.jpg --strict
```

## Parameters

- Fades: 0.2-0.4 s for overlays; 5-50 ms for audio.
- Loop length: exact multiple of the beat (e.g. 2.0 s at 120 BPM).
- Motion blur: `--motion-blur 4` for fast moves (scene renderer).
- Frame rate: 30 fps default; 60 fps for fast motion; 24 fps for filmic.

## Best practices

- One source of time: `__seek(ms)`; everything derives from it.
- Seed all randomness; never call `Math.random()` directly.
- Lock exposure/colour per clip; avoid per-frame grading.
- Test loops by rendering the last frame and comparing to frame 0.

## Amateur mistakes

- `Math.random()` inside the render loop (flicker every frame).
- Animations driven by `Date.now()` or CSS transitions with wall-clock timing.
- Text that reflows when a font loads late.
- Loops that jump at the seam.
- Mixing 24/30/60 fps sources without normalising.

## Failure detection

- `inspect_video.py`: `W_FLICKER`, `W_DUPLICATE_FRAMES`, `W_FREEZE`, `W_BLACK`.
- `qa_check.py`: frozen frames, "nothing moves", determinism failure.
- Contact sheet: element in different positions in consecutive frames (jitter).
- Loop seam: frame 0 ≠ last frame.

## Corrections

| Problem | Fix |
|---|---|
| Flicker | seed randomness; lock exposure; remove per-frame noise |
| Jitter | animate transform; round positions; smooth tracks |
| Pop | add fade in/out |
| Duplicates | normalise fps; check source capture |
| Loop break | make the function periodic; match first/last frame |
| Font swap | await `document.fonts.ready` in `__ready` |

## Checklist

- [ ] All animation is a pure function of time
- [ ] Randomness seeded; no wall-clock time
- [ ] Assets awaited before frame 0
- [ ] `inspect_video.py` clean (or issues explained)
- [ ] Loop seam checked (if looping)

## Acceptance criteria

Consecutive frames differ only by intended motion; the inspector reports no
flicker, duplicates, freezes or black frames; loops are seamless.

## Cross-references

`08-animation-curves.md`, `26` (`references/qa-checklist.md`), `27-self-correction.md`,
`scripts/inspect_video.py`, `scripts/qa_check.py`.

## Sources

- code2vid `references/quality-playbook.md` (determinism rules);
  `scripts/render_html.py` determinism flags (`--force-color-profile=srgb`, etc.).
- Frame-difference and flicker metrics: `scripts/media_analyze.py`.
