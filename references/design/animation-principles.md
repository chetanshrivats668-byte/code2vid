# Animation Principles

The 12 Disney principles, translated into code you can actually write.

## Easing vocabulary

| Job | Curve | Duration |
|---|---|---|
| Element enters | `cubic-bezier(0.16, 1, 0.3, 1)` (expo-out) | 0.5-0.8 s |
| Element exits | `cubic-bezier(0.7, 0, 0.84, 0)` (expo-in) | 0.25-0.4 s |
| Move A->B / camera | `cubic-bezier(0.65, 0, 0.35, 1)` (in-out) | 0.5-1.2 s |
| Playful pop | `cubic-bezier(0.34, 1.56, 0.64, 1)` (back-out) | 0.35-0.6 s |
| Continuous drift | linear or slow sine | full clip |

```js
const easeOutExpo = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const easeInExpo  = (x) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
const easeInOut   = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOutBack = (x) => { const c1 = 1.4, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
```

For editable velocity handles, load `timeline.js` and define a cubic-Bezier curve directly:

```js
const curve = C2V.core.velocity.bezier(0.22, 0.8, 0.24, 1);
const u = C2V.core.seg(t, 0.4, 1.2);
const p = curve(u);
const pxPerSecond = C2V.core.velocity.speedAt(curve, u, 600, 0.8);
```

Adjust the four Bezier values to change acceleration and deceleration. `speedAt` is an approximate
instantaneous speed in the same distance units per second as the move (pixels per second here).

## The principles that matter in 2D code

- **Staging:** one main movement at a time. Background slow and low-contrast, hero quick and
  decisive, text minimal so it stays readable.
- **Timing:** fast in, slow settle. A 0.6 s entrance with expo-out feels intentional; 0.6 s linear
  feels like a slideshow.
- **Stagger:** 40-120 ms between siblings (title lines, cards, list items, particles).
- **Overlapping action:** start the next move 100-200 ms before the previous settles.
- **Follow-through:** secondary elements (glow, shadow, underline, particles) lag the hero by
  100-250 ms and settle later.
- **Anticipation:** a small opposite move before a big one (scale 1 -> 0.94 -> 1.05 -> 1).
- **Arcs:** elements crossing the frame follow a slight curve, not a ruler-straight line.
- **Squash & stretch:** 2-6% scaleX/scaleY asymmetry on impacts (skip for type and UI).
- **Exaggeration:** bigger contrast between fast/slow, small/large, dark/bright.
- **Appeal:** pick one personality adjective (calm, punchy, luxurious, playful) and let easing and
  pacing express it consistently.

## Code: staggered entrance

```js
const seg = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const enter = (t, start, dur = 0.7, i = 0, stagger = 0.09) =>
  easeOutExpo(seg(t, start + i * stagger, start + i * stagger + dur));

lines.forEach((el, i) => {
  const p = enter(t, 0.4, 0.8, i, 0.1);
  el.style.opacity = p;
  el.style.transform = `translateY(${(1 - p) * 60}px)`;
});
```

## Code: anticipation + settle

```js
const p = seg(t, 0.6, 1.2);
const scale = p < 0.25 ? 1 - 0.06 * (p / 0.25)          // dip
            : p < 0.7  ? 0.94 + 0.16 * ((p - 0.25) / 0.45) // overshoot
            : 1.10 - 0.10 * ((p - 0.7) / 0.3);          // settle
el.style.transform = `scale(${scale})`;
```

## Amplitude sanity (1080 wide)

- Entrance offsets 20-90 px, not 500 px.
- Scale changes 0.9-1.1, not 0 -> 1 every time.
- Rotation 0-6 degrees for playful, 0 for corporate.
- Exception: a deliberate full-screen wipe or reveal.

## Common mistakes

- Linear easing everywhere (the #1 "code animation" tell).
- Everything moving at once with the same duration.
- Animating `top/left/width/height` instead of `transform`/`opacity`.
- Bouncing every element (bounce is a spice, not a base).
- Motion that never stops — text wobbling while being read.
- Durations over 1.2 s for simple entrances.

## Checklist

- [ ] Every entrance/exit uses an intentional ease.
- [ ] Siblings stagger 40-120 ms; overlapping action present.
- [ ] One main movement at a time.
- [ ] Amplitudes are tasteful (20-90 px, 0.9-1.1 scale).
- [ ] Secondary elements lag the hero.
- [ ] Text is stable once landed.
