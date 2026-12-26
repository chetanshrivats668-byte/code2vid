# code2vid Component Library

20 dependency-free, deterministic modules in `assets/components/`. Load them from a scene with
`/__skill__/components/<name>.js` (the renderer serves the skill's `assets/` folder at that path).

```html
<script src="/__skill__/components/timeline.js"></script>   <!-- always first -->
<script src="/__skill__/components/particles.js"></script>
<script>
  const fx = C2V.particles({ canvas: '#fx', count: 120, seed: 7, color: '#d6ff3f' });
  window.__seek = (ms) => fx.draw(ms / 1000);
</script>
```

**Contract**
- `timeline.js` must load first: it defines `C2V.core` (`clamp, seg, lerp, mix, ease, rng, enter, exit, beats`).
- Every animated component exposes `draw(t)` where `t` is **seconds** — call it from `window.__seek`.
- All randomness is seeded (`seed` option) so frames are reproducible.
- No network, no external libraries, no globals beyond `window.C2V`.
- For a portable scene (opened directly in a browser), copy the component file next to the HTML
  and change the `src` to a relative path.

## Index

| Module | API | Use it for |
|---|---|---|
| `timeline.js` | `C2V.core.{clamp,seg,lerp,mix,ease,velocity,rng,enter,exit,beats}` | every animated scene |
| `particles.js` | `C2V.particles(opts).draw(t)` | dust, sparks, starfields, data motes |
| `backgrounds.js` | `C2V.background(opts).draw(t)` | aurora, grid, stars, rays |
| `gradient-mesh.js` | `C2V.gradientMesh(opts).draw(t)` | premium multi-colour fields |
| `grain.js` | `C2V.grain(opts).draw(t)` | film grain, banding killer |
| `glow.js` | `C2V.glow(el, opts).set(i)`, `.radial()`, `.text()` | bloom on 1-2 accents |
| `lighting.js` | `C2V.lighting(opts).draw(t)`, `.vignette()`, `.rim()` | shafts, bloom, vignette, rim light |
| `glass.js` | `C2V.glass(el, opts)` | frosted cards, pills, panels |
| `kinetic-type.js` | `C2V.kinetic.{maskReveal,charStagger,trackingIn,typewriter}` | headline reveals |
| `charts.js` | `C2V.chart(opts).draw(t, start, dur)` | bar, line, donut |
| `infographics.js` | `C2V.infographics.{ring,count,callout}` | stats, progress, callouts |
| `morph.js` | `C2V.morph(opts).draw(p)`, `.circle/.star/.polygon` | shape morphing |
| `camera.js` | `C2V.camera(el, opts).apply(t, duration)` | push, pan, orbit, shake |
| `transitions.js` | `C2V.transition(a, b, opts).apply(t, start, dur)` | wipe, iris, slide, crossfade |
| `parallax.js` | `C2V.parallax(layers).apply(t, duration, travel)` | depth between layers |
| `physics.js` | `C2V.physics.{spring,projectile,bounce}` | springs, arcs, bounces |
| `product.js` | `C2V.product.{device,reflection,callout}` | phone/laptop shells, reflections |
| `math.js` | `C2V.math.{plot,epicycles,project3d}` | function plots, Fourier, 3D projection |
| `textures.js` | `C2V.texture(opts).draw(t)` | halftone, contour, blueprint, paper |
| `diagrams.js` | `C2V.diagram(opts).draw(t, start, dur)` | flow, network, timeline |

## Usage notes and pitfalls

**timeline.js** — `enter(t, start, dur, i, stagger)` returns eased 0..1 for sibling `i`.
`beats({heroIn: 0.3, copyIn: 1.4})` gives `.at(name)`, `.p(t, name, dur)`, `.all(t, duration)`.
Pitfall: calling `enter` with `t` in milliseconds — it expects seconds.

**particles.js** — options: `count, seed, color, accent, size:[min,max], speed:[min,max], drift,
depth, opacity:[min,max], connect, connectDist, glow, direction, spread, wrap`.
Pitfall: `connect > 0` is O(n^2) — keep `count <= 120` when connecting. Canvas must have explicit
`width`/`height` attributes matching the CSS size.

**backgrounds.js** — `kind: 'aurora' | 'grid' | 'stars' | 'rays'`. `colors[1]` is the base fill.
Pitfall: aurora uses `lighter` compositing — on a light background it washes out.

**gradient-mesh.js** — renders at `scale` (default 0.08) and upscales. `speed` 0.2-0.4 is calm.
Pitfall: more than 5 colours turns to mud; keep 3-4.

**grain.js** — `amount` 0.02-0.04. Regenerates a `tile`-sized noise texture per frame from a seeded
RNG. Pitfall: `amount > 0.08` looks dirty; `overlay` blending needs a mid-tone backdrop.

**glow.js** — `set(intensity)` drives `drop-shadow` + opacity. Pitfall: applying glow to body copy
hurts legibility; glow the hero object only.

**lighting.js** — `kind: 'shafts' | 'bloom'`; `origin` is 0..1 of the canvas. `vignette(el, 0.16)`
appends an overlay div; `rim(el)` adds a 1 px inner highlight.
Pitfall: shafts need a dark field to read; keep `alpha` 0.08-0.16.

**glass.js** — sets `backdrop-filter`, border, inner highlight, shadow. Pitfall: `backdrop-filter`
needs something behind it to blur; on a flat fill it looks like a plain box.

**kinetic-type.js** — `maskReveal` wraps each child line in an overflow-hidden span; `charStagger`
splits into characters; `trackingIn` animates letter-spacing; `typewriter` is time-based.
Pitfall: `maskReveal` expects one child element per line. Do not animate type after it lands.

**charts.js** — `kind: 'bar' | 'line' | 'donut'`; `data` numbers, `labels` optional, `valueFormat`
formats the value labels. Pitfall: always label real or clearly-marked sample data; never invent
statistics. Bars auto-scale to 1.15x the largest value unless `max` is set.

**infographics.js** — `ring(el, {value})` returns `.set(p)`; `count(el, from, to, p, fmt)` writes
text; `callout(pin, label)` returns `.set(p)`. Pitfall: `ring` replaces the element's innerHTML.

**morph.js** — both point sets must have the same length; use `C2V.morph.polygon(points, n)` to
resample. Pitfall: mismatched lengths silently drop points.

**camera.js** — `push` 0.05-0.06, `pan` in px, `orbit` in degrees, `shake` in px, `focus` in px blur.
Pitfall: `apply` overwrites `transform` on the element — do not also transform it elsewhere.

**transitions.js** — `kind: 'wipe' | 'iris' | 'slide' | 'crossfade' | 'matchcut'`; `apply(t, start, dur)`.
Pitfall: it sets `clip-path`/`opacity` on layer B; keep B above A in z-order.

**parallax.js** — `layers: [{el, depth}]`; `apply(t, duration, {x, y})`. Pitfall: depth 0.3/0.7/1.0
for bg/mid/fg; larger travel values look like a camera whip.

**physics.js** — `spring({from, to, stiffness, damping})` returns `f(t)`; `projectile` returns
`f(t) -> {x, y}`; `bounce` returns `f(t) -> y`. Pitfall: `t` is seconds since the motion started —
pass `t - startTime`; negative values return `from`.

**product.js** — `device(el, {kind})` styles a shell; `reflection(el)` clones it mirrored below;
`callout(el, label)` returns `.set(p)`. Pitfall: `reflection` appends to the parent — give the parent
enough room or it clips.

**math.js** — `plot({fn, domain, range})` returns `.draw(p)`; `epicycles({terms})` returns
`.draw(t)`; `project3d({width, height, fov})` returns `(x, y, z, rotY, rotX) -> {x, y, scale}`.
Pitfall: `plot` samples `fn` at `samples` points — keep `fn` cheap.

**textures.js** — `kind: 'halftone' | 'contour' | 'blueprint' | 'paper' | 'dots'`. Pitfall: one
texture language per piece; `paper` draws 2600 strokes — fine for stills, slow for long videos.

**diagrams.js** — `kind: 'flow' | 'network' | 'timeline'`; node `x`/`y` are 0..1 of the canvas.
Pitfall: edges reference node ids; unknown ids are skipped silently.

## Combining components (a reliable recipe)

```js
// 1. background field          2. atmosphere        3. hero + type        4. finish
const bg    = C2V.background({ canvas: '#bg', kind: 'aurora', seed: 4 });
const fx    = C2V.particles({ canvas: '#fx', count: 90, seed: 7, color: '#d6ff3f' });
const cam   = C2V.camera('#stage', { push: 0.05 });
const grain = C2V.grain({ canvas: '#grain', amount: 0.03, seed: 3 });
const rev   = C2V.kinetic.maskReveal('#head');

window.__seek = (ms) => {
  const t = ms / 1000;
  bg.draw(t); fx.draw(t); cam.apply(t, DURATION); grain.draw(t); rev(t, 0.3, 0.8, 0.1);
};
```

## Checklist

- [ ] `timeline.js` loaded before any other component.
- [ ] Every animated component is called from `window.__seek` with seconds.
- [ ] Canvas elements have explicit `width`/`height` attributes.
- [ ] Seeds are fixed (no `Math.random()`).
- [ ] At most 2-3 components per frame carry the visual weight; the rest are quiet.
- [ ] `qa_check.py` passes after adding components (they can push text off-canvas).
