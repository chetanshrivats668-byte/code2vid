# Abstract & Generative Art

## Rules that matter

- **Give randomness a rule.** A flow field, a grid, an orbit, a noise function — structure is what
  separates generative art from noise.
- **Seed everything.** `C2V.core.rng(seed)` — never `Math.random()`.
- **3-4 hues max**, gradients allowed, grain 3-4%, vignette 15-20%.
- **Composition still applies:** one focal area, 30-40% quiet space, a clear reading order.
- **Motion is continuous and slow.** Drift, morph, breathe — no sudden jumps.
- **Loops must close:** periodic functions whose phases complete whole cycles.

## Techniques

| Technique | Look | Component |
|---|---|---|
| flow field | silky particle trails | `particles.js` + a noise function |
| gradient mesh | premium colour field | `gradient-mesh.js` |
| aurora | soft drifting blobs | `backgrounds.js` kind `aurora` |
| halftone / contour | print-like texture | `textures.js` |
| epicycles | mathematical curves | `math.js` |
| shape morph | organic transformation | `morph.js` |
| starfield | depth and motion | `backgrounds.js` kind `stars` |

## Code: flow field

```js
const rand = C2V.core.rng(11);
const pts = Array.from({ length: 900 }, () => ({ x: rand() * W, y: rand() * H, life: rand() }));
window.__seek = (ms) => {
  const t = ms / 1000;
  ctx.clearRect(0, 0, W, H);
  for (const p of pts) {
    const a = Math.sin(p.x * 0.004 + t * 0.3) * Math.cos(p.y * 0.004 - t * 0.2) * Math.PI * 2;
    const nx = p.x + Math.cos(a) * 2.2;
    const ny = p.y + Math.sin(a) * 2.2;
    ctx.strokeStyle = `hsla(${200 + Math.sin(a) * 40}, 80%, 62%, 0.35)`;
    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(nx, ny); ctx.stroke();
    p.x = ((nx % W) + W) % W;
    p.y = ((ny % H) + H) % H;
  }
};
```

Note: this mutates state per frame — fine for a still or a forward-only render, but it breaks
determinism for random-access seeking. For video, compute each particle's position as a pure
function of `t` instead (see `particles.js`).

## Code: periodic loop

```js
// every term completes a whole number of cycles over DURATION -> seamless loop
const k = 2 * Math.PI / DURATION;
const x = Math.sin(t * k * 2) * 120;
const y = Math.cos(t * k * 3) * 80;
```

## Common mistakes

- Pure `Math.random()` per frame (flicker, non-deterministic).
- No structure — just scattered dots.
- Rainbow palettes with no dominant hue.
- Motion so fast it reads as noise.
- Loops that jump at the seam.

## Checklist

- [ ] Seeded RNG; positions are a pure function of time for video.
- [ ] A visible rule/structure (field, grid, orbit).
- [ ] 3-4 hues, grain, vignette.
- [ ] One focal area, 30-40% quiet space.
- [ ] Loop closes exactly (if looping).
