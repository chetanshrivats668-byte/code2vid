# Product Advertisements

## Rules that matter

- **Hero object 50-65% of the frame.** One product, one angle, one light.
- **Studio dark field** + one radial accent glow behind the product + rim light on the top-left edge.
- **Contact shadow + ambient shadow** so the product sits in space (never floats flat).
- **Specular sweep:** a narrow white gradient band crossing the product once (0.6 s) sells "premium".
- **Copy hierarchy:** kicker (uppercase, tracked) -> headline (2-5 words) -> one benefit line -> CTA.
- **CTA holds >= 1.5 s.** It is the only thing the viewer must remember.
- **Do not invent specs, prices or awards.** Use what the user gave you.

## Beat sheet (6 s vertical)

| Time | Beat | What moves |
|---|---|---|
| 0.0-0.8 s | establish | glow breathes, product hinted at 55% opacity |
| 0.8-1.8 s | hero | product settles: scale 0.94 -> 1, y +60 -> 0 |
| 1.8-2.8 s | claim | headline mask-reveals, 2 lines |
| 2.8-3.8 s | proof | spec callout draws, number counts |
| 3.8-4.6 s | offer | CTA pops (back-out) |
| 4.6-6.0 s | hold | nothing moves; CTA + product + headline |

## Code: product hero

```html
<div id="stage">
  <div class="glow"></div>
  <div class="product" id="phone">
    <div class="screen"></div>
  </div>
  <div class="copy">
    <p class="kicker">NEW · 2026</p>
    <h1>Quiet power.</h1>
    <p class="sub">48-hour battery. Titanium body.</p>
  </div>
  <div class="cta">Pre-order</div>
</div>
```

```css
.glow { position: absolute; left: 50%; top: 34%; width: 900px; height: 900px; transform: translate(-50%,-50%);
  background: radial-gradient(circle, rgba(214,255,63,.20), transparent 62%); }
.product { position: absolute; left: 50%; top: 30%; width: 380px; height: 760px;
  transform: translate(-50%,-50%); border-radius: 58px; padding: 12px; background: #0b0e14;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.14), inset 0 2px 0 rgba(255,255,255,.10),
              0 40px 90px rgba(0,0,0,.55), 0 8px 24px rgba(0,0,0,.45); }
.screen { width: 100%; height: 100%; border-radius: 46px;
  background: linear-gradient(160deg, #1b2a4a, #0b0e14 60%, #123); }
```

```js
const sweep = document.querySelector('.sweep');
window.__seek = (ms) => {
  const t = ms / 1000;
  const p = easeOutExpo(seg(t, 0.8, 1.6));
  phone.style.transform = `translate(-50%,-50%) translateY(${(1 - p) * 60}px) scale(${0.94 + 0.06 * p})`;
  phone.style.opacity = 0.55 + 0.45 * p;
  const s = seg(t, 2.0, 2.6);                       // specular sweep
  sweep.style.transform = `translateX(${-120 + 240 * s}%)`;
  sweep.style.opacity = s > 0 && s < 1 ? 0.55 : 0;
};
```

## Copy formulas that work

- "Quiet power." / "Built for the long run." / "Less, but better."
- Benefit line: one concrete fact (battery, weight, material, time).
- CTA: verb + object ("Pre-order", "Shop the roast", "See the specs").

## Common mistakes

- Product too small, or two products competing.
- Flat product with no shadow or rim light.
- Glow on everything.
- Specs invented or unverifiable.
- CTA appearing before the headline.
- Ending on a moving frame.

## Checklist

- [ ] One hero product, 50-65% of the frame, dimensional (rim + shadows).
- [ ] One accent glow behind it; specular sweep once.
- [ ] Copy hierarchy: kicker -> headline -> benefit -> CTA.
- [ ] CTA holds >= 1.5 s; final frame still.
- [ ] No invented specs, prices or awards.
