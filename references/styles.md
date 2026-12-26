# code2vid Style System

A style is a set of *decisions* — composition, type, colour, light, material, motion — not a filter.
Pick one primary style, optionally one secondary influence, and commit to both for the whole piece.

**How to use:** link the preset for its tokens, then follow the rules below.

```html
<link rel="stylesheet" href="/__skill__/styles/premium-product.css">
<style>
  body { background: var(--bg); color: var(--ink); font-family: var(--font-text); }
  h1   { font-family: var(--font-display); letter-spacing: var(--tracking-display); }
</style>
```

Presets live in `assets/styles/<name>.css` and define `--bg --surface --ink --muted --accent
--line --font-display --font-text --radius --stroke --grain --vignette --ease-* --dur-* --tracking-*`.

## Quick matrix

| Style | Composition | Type | Colour | Motion | Best for |
|---|---|---|---|---|---|
| minimalist | one focal point, 40%+ space, left or centre axis | one family, 2 weights, huge scale jump | paper + ink + 1 accent | slow, few moves, long holds | brand statements, quotes, posters |
| cinematic | rule of thirds, layered depth, letterbox | wide-tracked caps or serif title | deep shadows + warm key | slow push-in, parallax, 24-30 fps feel | titles, trailers, mood pieces |
| editorial | asymmetric grid, hairlines, oversized numerals | serif display + sans body, italic accent | paper, ink, one primary | type-led reveals, page-turn cuts | articles, reports, covers |
| documentary | centred subject, lower-third captions | neutral sans, small caps labels | desaturated, one warm accent | restrained, observational | explainers, case studies |
| premium-product | hero object 50-65% of frame, generous margin | heavy sans, tight tracking | near-black + one electric accent | slow orbit, specular sweep, settle | product launches, ads |
| futuristic | grid horizon, centred symmetry | wide geometric sans, tracked labels | cyan/violet on near-black | scan lines, glitch-free drift | tech, AI, sci-fi UI |
| retro | centred sun/stripes, symmetric | heavy display, tight | warm orange/cream/brown | grain, slow zoom, stepped cuts | nostalgia, music, events |
| pixel-art | strict grid, integer scaling | monospace, no AA | 8-16 colour palette | stepped easing, 8-12 fps feel | games, dev culture |
| hand-drawn | loose, off-grid, annotations | handwriting display + clean body | paper + ink + marker | wobble, draw-on strokes | education, friendly brands |
| flat-illustration | bold shapes, clear silhouette | geometric sans | 3-4 flat colours, no gradients | shape morphs, pops | social, onboarding, kids |
| isometric | 30° grid, stacked volumes | clean sans, small labels | light bg + 3-tone faces | build-up, conveyor motion | tech diagrams, logistics |
| educational | clear zones, labelled parts | large legible sans, high contrast | calm dark or light + semantic colours | step-by-step, hold per step | explainers, courses |
| motion-graphics | bold shapes, kinetic type | ultra-bold sans | high contrast + 2 accents | snappy, staggered, pops | promos, social, intros |
| brutalist | deliberate imbalance, raw grid | Arial Black + mono | black/white + one loud accent | hard cuts, no easing | statements, culture, events |
| corporate | 12-col grid, aligned, calm | semibold sans | blue + neutral | subtle fades, no bounce | B2B, finance, internal |
| abstract | generative field, no subject | minimal or none | 3-4 hues, gradients | continuous drift, morph | idents, backgrounds, art |
| luxury | centred, wide margins, one object | serif display, wide tracking | ink + champagne gold | very slow, long holds | premium goods, hospitality |
| procedural-3d | centred volume, depth fog | light sans, tracked labels | dark + cool accent | slow orbit, light sweep | tech products, science |

## Per-style implementation notes

### minimalist
- 60-70% of the canvas is background. One element carries the message.
- Type: 2 sizes only (e.g. 132 / 34). Line-height 1.0 display, 1.5 body.
- Motion: one entrance, one slow drift. Hold the end frame >= 2 s.
- Mistake: adding a second accent or a decorative line "to fill space". Delete instead.

### cinematic
- Build 3 depth planes: haze/sky (blurred), silhouette midground, crisp foreground type.
- Light: one warm key from a low angle, cool fill; rim-light the silhouette edge.
- Letterbox bars at 5.5% top/bottom; title in the lower third, tracked +0.2em.
- Motion: 1 -> 1.06 push over the clip, parallax 0.3/0.7/1.0, 0.5 s crossfades.
- Mistake: fast zooms, saturated colours, centred symmetrical title.

### editorial
- 12-column grid with visible hairlines; let one element break the grid deliberately.
- Serif display + sans body; one italic word in the display face for emphasis.
- Oversized numerals (200-320 px) as a graphic element, not a label.
- Motion: mask-reveal lines top->bottom, 90 ms stagger; rules grow from left.
- Mistake: centring everything; using more than one accent.

### documentary
- Subject centred or on a third; caption block bottom-left inside the safe area.
- Desaturate everything except one warm accent (skin/light tone).
- Motion: slow drift, no bounce, cuts on action.
- Mistake: glossy gradients and glow — they read as advertising, not documentary.

### premium-product
- Hero object 50-65% of the frame, floating with a soft contact shadow + wide ambient shadow.
- Rim light on the top-left edge, inner shadow bottom-right; one radial accent glow behind.
- Specular sweep: a narrow white gradient band crossing the object once (0.6 s).
- Type: heavy display, -0.04em tracking; micro-labels uppercase +0.18em.
- Motion: object settles (scale 0.94 -> 1, expo-out), then copy, then CTA hold >= 1.5 s.
- Mistake: glowing everything, or a flat object with no shadow.

### futuristic
- Horizon grid at 60-65% height, vanishing point centred; thin 1-1.5 px strokes.
- Cyan primary, violet secondary, near-black field; glow only on 1-2 elements.
- Motion: scan-line drift, data ticks counting, no chaotic glitch.
- Mistake: neon on every edge; unreadable thin text on busy grids.

### retro
- Sun with horizontal stripe cut-outs, warm gradient sky, grain 4-5%.
- Palette: cream, orange, rust, brown; avoid pure white.
- Motion: slow zoom, stepped cuts (2-3 frames), vinyl-style rotation.
- Mistake: modern flat colours — they kill the period feel.

### pixel-art
- Draw on an integer pixel grid (e.g. 4 px units); `image-rendering: pixelated` on scaled art.
- 8-16 colours max; no anti-aliased gradients; dither instead.
- Motion: `steps()` easing, 8-12 fps feel, 2-4 frame animations.
- Mistake: mixing smooth CSS shadows with pixel art.

### hand-drawn
- Slight rotation (-1.5 to 1.5 deg) and 1-2 px wobble on shapes; uneven stroke widths.
- Paper texture + ink lines; one marker accent colour.
- Motion: draw-on strokes (stroke-dashoffset), gentle overshoot.
- Mistake: perfect geometry — it reads as corporate, not hand-made.

### flat-illustration
- Solid fills only; 3-4 colours; shapes built from circles, rounded rects and simple paths.
- Strong silhouettes readable at 200 px.
- Motion: shape morphs, pops with back-out, staggered groups.
- Mistake: adding gradients/shadows "for depth" — flat means flat.

### isometric
- 30-degree axes: `transform: rotate(-30deg) skewX(30deg)` or explicit 2:1 pixel steps.
- Three tones per volume: top (lightest), left (mid), right (darkest).
- Motion: elements rise into place, conveyor belts, stacked build-up.
- Mistake: inconsistent light direction between volumes.

### educational
- One concept per frame; label every part; keep 30%+ quiet space for the label.
- Type >= 36 px at 1080p; contrast >= 4.5:1; semantic colours (green = correct, amber = caution).
- Motion: step-by-step, hold each step >= 1.2 s, highlight the part being explained.
- Mistake: cramming three concepts into one frame.

### motion-graphics
- Bold geometric shapes, ultra-bold type, 2 accent colours + white.
- Snappy easing (0.4-0.6 s), 60-120 ms stagger, pops with back-out.
- Motion: one hero move at a time, match cuts between beats.
- Mistake: linear easing and everything moving at once.

### brutalist
- Raw type at extreme sizes, hard 4 px borders, visible grid, deliberate imbalance.
- Black/white + one loud accent; monospace for labels.
- Motion: hard cuts, no easing, type slams into place.
- Mistake: softening it with rounded corners and shadows.

### corporate
- 12-column grid, everything aligned, generous padding, one clear CTA.
- Blue + neutral greys; subtle 1 px borders; no glow.
- Motion: 0.4-0.6 s fades and 20 px rises; no bounce, no spin.
- Mistake: stock-photo gradients and clip-art icons.

### abstract
- No literal subject: fields, flows, particles, morphing forms.
- 3-4 hues, gradients allowed, grain 3-4%, vignette 15-20%.
- Motion: continuous drift, slow morphs, periodic loops.
- Mistake: random noise with no structure — give it a rule (flow field, grid, orbit).

### luxury
- Centred composition, wide margins (10-12%), one object, one line of copy.
- Serif display, tracking +0.04em display / +0.34em labels; champagne gold on ink.
- Motion: very slow (1.1 s entrances), long holds, no bounce.
- Mistake: bright saturated gold (#ffd700) — use muted champagne (#c9a227).

### procedural-3d
- One volume, one key light, depth fog toward the background.
- Shade faces by normal (top lightest, side mid, bottom darkest); add a soft ground shadow.
- Motion: slow orbit (5-10 deg/s), light sweep, no fast spins.
- Mistake: flat single-tone solids with no shading.

## Combining styles

Combine a **primary** (composition + colour) with a **secondary** (type or motion), never two of each:

| Combination | Result |
|---|---|
| editorial + motion-graphics | kinetic editorial titles |
| cinematic + luxury | premium film title card |
| futuristic + isometric | technical product diagram |
| minimalist + hand-drawn | friendly explainer poster |
| premium-product + procedural-3d | 3D product hero |
| brutalist + editorial | culture poster / event identity |

State the combination in the spec comment, e.g. `Style: cinematic primary + luxury type`.

## Inventing a new style

1. Name the mood in one adjective (calm, punchy, luxurious, clinical).
2. Choose 3 constraints you will not break (e.g. "no gradients", "one accent only", "all type left-aligned").
3. Derive the palette from the subject (coffee -> roast browns + crema; ocean -> deep teal + foam).
4. Pick one motion signature (e.g. "everything settles from below with expo-out").
5. Write the tokens into `:root` so the whole piece stays consistent.

## Checklist

- [ ] One primary style named in the spec comment; every element obeys it.
- [ ] Palette matches the preset (or a deliberate, documented variation).
- [ ] Type families and tracking match the style.
- [ ] Motion signature matches the style (snappy vs slow).
- [ ] No element from a different style sneaked in (e.g. a neon glow in a minimalist piece).
