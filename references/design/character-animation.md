# Character Animation

Code-rendered characters are stylised (SVG/CSS shapes), not photoreal. Lean into that.

## Rules that matter

- **Build from primitives:** head (circle), body (rounded rect), limbs (capsules). Group them so
  each part can rotate around its joint.
- **Rig with transforms, not redraws:** `transform-origin` at the joint, rotate the limb.
- **Squash & stretch** 2-6% on impacts; keep volume roughly constant.
- **Anticipation** before a jump or gesture; **follow-through** after.
- **Blink and breathe:** a 0.12 s blink every 3-5 s and a 1-2% breathing scale make a character
  feel alive.
- **One emotion at a time:** eyebrows + mouth + posture must agree.
- **Keep it simple:** 5-9 shapes per character reads better than 40.

## Code: a rigged limb

```html
<div class="char">
  <div class="head"></div>
  <div class="torso"></div>
  <div class="arm arm-l"></div>
  <div class="arm arm-r"></div>
</div>
```

```css
.char { position: relative; width: 240px; height: 420px; }
.head  { position: absolute; left: 70px; top: 0; width: 100px; height: 100px; border-radius: 50%;
         background: #f2c9a0; }
.torso { position: absolute; left: 60px; top: 96px; width: 120px; height: 190px; border-radius: 40px;
         background: #2d6cdf; }
.arm   { position: absolute; top: 110px; width: 34px; height: 150px; border-radius: 17px;
         background: #2d6cdf; transform-origin: 50% 12px; }
.arm-l { left: 34px; }
.arm-r { left: 172px; }
```

```js
window.__seek = (ms) => {
  const t = ms / 1000;
  const wave = Math.sin(t * 6) * 0.5;                 // radians
  document.querySelector('.arm-r').style.transform = `rotate(${-0.6 + wave}rad)`;
  const breathe = 1 + Math.sin(t * 1.6) * 0.015;
  document.querySelector('.char').style.transform = `scaleY(${breathe})`;
  const blink = (t % 3.4) < 0.12 ? 0.1 : 1;           // deterministic blink
  document.querySelector('.head').style.transform = `scaleY(${blink})`;
};
```

## Code: walk cycle (procedural)

```js
const phase = t * 2 * Math.PI * 1.6;                  // 1.6 steps per second
legL.style.transform = `rotate(${Math.sin(phase) * 0.5}rad)`;
legR.style.transform = `rotate(${-Math.sin(phase) * 0.5}rad)`;
body.style.transform = `translateY(${Math.abs(Math.sin(phase)) * -8}px)`;
```

## Emotion cheat sheet

| Emotion | Eyebrows | Mouth | Posture |
|---|---|---|---|
| happy | raised | wide arc | upright, open |
| curious | one raised | small o | head tilt |
| worried | inner up | flat/wavy | shoulders in |
| confident | level | slight smile | chest out |

## Common mistakes

- Photoreal ambition with vector shapes (uncanny).
- Limbs rotating around the wrong origin (detached joints).
- No idle motion — the character looks frozen.
- Random `Math.random()` blinks (non-deterministic frames).
- Too many shapes and details at small size.

## Checklist

- [ ] 5-9 shapes; readable silhouette at 200 px.
- [ ] Joints rotate around the correct origin.
- [ ] Idle motion (breath/blink) present and deterministic.
- [ ] Anticipation + follow-through on big moves.
- [ ] Emotion consistent across face and posture.
