# Lighting & Shadows

## Rules that matter

- **One light direction per frame.** Top-left is the calm default. Highlights on that side, shadows
  on the opposite side, consistently on every object.
- **Layered shadows beat one big blur:** a tight contact shadow + a wide ambient shadow.
- **Tint shadows** toward the background hue on dark scenes (never pure black on a coloured field).
- **Rim light** (1 px inner highlight) makes flat shapes feel dimensional.
- **Glow with restraint:** 1-2 glowing accents max. Everything glowing = nothing glows.
- **Vignette** 8-18% darkening at the corners focuses the eye and adds finish.
- **Banding:** long low-contrast gradients band in 8-bit — add 2-4% grain.

## Code: dimensional object

```css
.orb {
  border-radius: 50%;
  background: radial-gradient(circle at 34% 30%, #e8ff8a, #a8d92b 46%, #4d6b12 100%);
  box-shadow:
    inset -30px -40px 90px rgba(0,0,0,.45),   /* inner shadow away from the light */
    inset 12px 14px 40px rgba(255,255,255,.18), /* inner highlight toward the light */
    0 2px 6px rgba(0,0,0,.35),                 /* contact shadow */
    0 40px 120px rgba(0,0,0,.55);              /* ambient shadow */
}
```

## Code: light source + falloff

```css
.field {
  background:
    radial-gradient(700px 700px at 50% 34%, rgba(214,255,63,.16), transparent 62%),
    #0b0e14;
}
```

```js
// canvas bloom behind a hero (C2V.glow.radial)
C2V.glow.radial(ctx, cx, cy, 520, 'rgba(214,255,63,0.22)', 1);
```

## Code: vignette + grain finish

```js
C2V.lighting.vignette('#stage', 0.16);          // radial darkening overlay
const grain = C2V.grain({ canvas: '#grain', amount: 0.03, seed: 3 });
```

## Shadow scale

| Elevation | Shadow |
|---|---|
| flat | none |
| card | `0 2px 6px rgba(0,0,0,.35), 0 18px 40px rgba(0,0,0,.35)` |
| floating | `0 4px 10px rgba(0,0,0,.4), 0 40px 90px rgba(0,0,0,.5)` |
| hero | `0 8px 20px rgba(0,0,0,.45), 0 60px 140px rgba(0,0,0,.6)` |

## Common mistakes

- Shadows on both sides of an object (kills the light logic).
- Pure black shadows on a coloured background (looks dirty).
- Glow on text, cards, borders and icons all at once.
- A flat object with no shadow floating on a flat background.
- Vignette so strong it looks like a dark frame.
- Grain above 8% (looks like noise, not film).

## Checklist

- [ ] One light direction; highlights and shadows agree on every object.
- [ ] Shadows are layered (contact + ambient) and tinted.
- [ ] Rim/inner highlight on dimensional shapes.
- [ ] 1-2 glowing accents max.
- [ ] Vignette 8-18%, grain 2-4%.
- [ ] No visible banding in gradients.
