# 2D & 3D Graphics

## Choosing the technique

| Need | Technique | Why |
|---|---|---|
| Text, layout, cards | HTML + CSS | real text wrapping, fonts, filters |
| Icons, logos, line art, charts | inline SVG | crisp vectors, tiny source |
| Particles, noise, procedural raster | Canvas 2D | direct pixel control |
| Gradients in motion, fluid, glow | Canvas 2D or WebGL shader | per-pixel effects |
| Real 3D, lighting, depth | WebGL / Three.js (only if needed) | true perspective + shading |
| Pseudo-3D (isometric, orbit) | CSS 3D transforms or 2D projection | cheap, deterministic |

## 2D: crisp shapes

```html
<svg viewBox="0 0 400 400" width="400" height="400">
  <defs>
    <radialGradient id="g" cx="34%" cy="30%">
      <stop offset="0%" stop-color="#e8ff8a"/>
      <stop offset="46%" stop-color="#a8d92b"/>
      <stop offset="100%" stop-color="#4d6b12"/>
    </radialGradient>
  </defs>
  <circle cx="200" cy="200" r="160" fill="url(#g)"/>
</svg>
```

- Use `viewBox` + explicit `width`/`height`; scale with CSS, not by editing coordinates.
- Prefer SVG for anything that must stay crisp at 2x.
- `shape-rendering="geometricPrecision"` for thin strokes.

## Pseudo-3D: projection in 2D

```js
// C2V.math.project3d — rotate a point and project it
const proj = C2V.math.project3d({ width: 1080, height: 1080, fov: 700, distance: 4 });
const p = proj(x, y, z, rotY, rotX);
ctx.arc(p.x, p.y, 6 * p.scale * 4, 0, Math.PI * 2);
```

Sort draw order by `p.z` (far first) for correct occlusion.

## Pseudo-3D: CSS transforms

```css
.scene { perspective: 1200px; }
.cube { transform-style: preserve-3d; transform: rotateX(-18deg) rotateY(24deg); }
.face { position: absolute; backface-visibility: hidden; }
```

## Shading a volume (no WebGL)

```js
// three-tone faces: top lightest, left mid, right darkest
const tones = { top: '#ffffff', left: '#dbe4ee', right: '#b9c7d6' };
```

## WebGL (only when the concept needs it)

```js
const gl = canvas.getContext('webgl');
// keep it to one full-screen quad + fragment shader; drive `u_time` from __seek
window.__seek = (ms) => { gl.uniform1f(uTime, ms / 1000); gl.drawArrays(gl.TRIANGLES, 0, 3); };
```

- Headless Chrome needs `--enable-unsafe-swiftshader` (the renderer passes it).
- Keep shaders simple; test one frame before rendering a clip.
- WebGL output can differ slightly across GPUs — prefer Canvas 2D when determinism matters.

## Common mistakes

- Using WebGL/Three.js for something CSS could do (adds fragility, no visual gain).
- Rasterising SVG at 1x then scaling up (blurry).
- Mixing 2D and 3D perspectives in one frame without a reason.
- No occlusion sorting in pseudo-3D (far objects drawn over near ones).
- Canvas without explicit `width`/`height` attributes (blurry, wrong aspect).

## Checklist

- [ ] Technique matches the need (table above).
- [ ] SVG has `viewBox` + explicit size; shapes stay crisp at 2x.
- [ ] Pseudo-3D sorts by depth.
- [ ] Shading has 3 tones and one light direction.
- [ ] WebGL only if needed; one frame tested first.
