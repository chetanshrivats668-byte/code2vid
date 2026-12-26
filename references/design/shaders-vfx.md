# Shaders & Visual Effects

## When to use what

| Effect | Cheapest reliable route |
|---|---|
| glow / bloom | CSS `drop-shadow` or canvas radial gradient |
| blur / depth of field | CSS `filter: blur()` on background layers |
| grain | `grain.js` (canvas noise tile) |
| vignette | CSS radial-gradient overlay |
| light shafts | `lighting.js` kind `shafts` |
| chromatic aberration | two offset copies with `mix-blend-mode: screen` |
| displacement / fluid | WebGL fragment shader |
| noise field | canvas value noise or WebGL |

Prefer CSS/canvas. Reach for WebGL only when the effect is genuinely per-pixel.

## CSS effects

```css
.bloom   { filter: drop-shadow(0 0 40px rgba(214,255,63,.55)) drop-shadow(0 0 90px rgba(214,255,63,.35)); }
.dof     { filter: blur(14px); }                       /* background plane only */
.vignette{ background: radial-gradient(120% 100% at 50% 45%, transparent 45%, rgba(0,0,0,.18) 100%); }
.chroma  { text-shadow: -2px 0 rgba(255,0,80,.5), 2px 0 rgba(0,200,255,.5); }
```

## Canvas effects

```js
// soft bloom behind a hero
C2V.glow.radial(ctx, cx, cy, 520, 'rgba(214,255,63,0.22)', 1);

// light shafts
const light = C2V.lighting({ canvas: '#light', kind: 'shafts', color: '#ffd9a0', alpha: 0.12 });
window.__seek = (ms) => light.draw(ms / 1000);
```

## WebGL fragment shader (minimal, deterministic)

```js
const gl = canvas.getContext('webgl');
const vs = `attribute vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }`;
const fs = `precision highp float;
  uniform float u_time; uniform vec2 u_res;
  void main(){
    vec2 uv = gl_FragCoord.xy / u_res;
    float n = sin(uv.x * 8.0 + u_time) * cos(uv.y * 6.0 - u_time * 0.7);
    gl_FragColor = vec4(vec3(0.05 + 0.1 * n), 1.0);
  }`;
// compile, link, bind a full-screen triangle, then:
window.__seek = (ms) => { gl.uniform1f(uTime, ms / 1000); gl.drawArrays(gl.TRIANGLES, 0, 3); };
```

- The renderer passes `--enable-unsafe-swiftshader`, so WebGL works headless without a GPU.
- Keep shaders cheap: no loops over 64 iterations, no texture lookups in loops.
- WebGL output can differ slightly across GPUs; for pixel-exact determinism prefer Canvas 2D.

## Effect budget

- 1-2 glowing accents per frame.
- One blur plane (background) — blurring everything looks like a mistake.
- Grain 2-4%, vignette 8-18%.
- Chromatic aberration only on a title or a single accent, 1-2 px.

## Common mistakes

- Glow on text, cards, borders and icons at once.
- Blurring the hero or the type.
- Heavy shaders that make a 6 s clip take 10 minutes.
- Effects that change between frames (non-deterministic noise).
- Using WebGL for a static gradient.

## Checklist

- [ ] Cheapest technique that achieves the effect.
- [ ] Effect budget respected (1-2 glows, one blur plane).
- [ ] Deterministic: no time-based randomness, `u_time` from `__seek`.
- [ ] WebGL tested on one frame before the full clip.
- [ ] No banding (grain added to gradients).
