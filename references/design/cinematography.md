# Cinematography & Camera Movement

## Rules that matter

- **Framing:** rule of thirds for subjects, centre for symmetry/authority, lower third for titles.
- **Lens feel:** wide (short focal) = distortion, energy; long (long focal) = compression, calm.
  In code: `scale` + `perspective` + parallax approximate it.
- **Depth:** three planes (far/mid/near) with different blur and parallax speed.
- **Camera moves are slow.** Push-in 1 -> 1.05-1.06 over the clip; pan 2-4% of the width.
- **One move per shot.** A push OR a pan OR an orbit — not all three.
- **Motivated transitions:** match cut, wipe from an existing shape, colour wash. 0.3-0.6 s.
- **Aspect and letterbox:** 2.39:1 bars at ~5.5% top/bottom for a cinematic feel.
- **Frame 0 is the poster frame.** Compose it fully; feeds autoplay muted and show frame 0.

## Camera moves in code

```js
// push-in (dolly) — the safest, most cinematic move
stage.style.transform = `scale(${1 + 0.06 * easeInOutSine(seg(t, 0, DURATION))})`;

// pan with parallax
const p = easeInOutSine(seg(t, 0, DURATION));
bg.style.transform   = `translateX(${-40 * 0.3 * p}px)`;
mid.style.transform  = `translateX(${-40 * 0.7 * p}px)`;
hero.style.transform = `translateX(${-40 * 1.0 * p}px)`;

// orbit (pseudo-3D): rotate the object and shift its highlight
const a = 0.25 * easeInOutSine(seg(t, 0, DURATION));
obj.style.transform = `rotateY(${a}rad) rotateX(${a * 0.2}rad)`;
```

Use `C2V.camera('#stage', { push: 0.06, pan: [0, -18] })` for the standard case.

## Shot grammar for a 6-8 s clip

| Time | Shot | Move |
|---|---|---|
| 0.0-1.2 s | establish | slow push-in begins |
| 1.2-2.4 s | hero reveal | push continues, hero settles |
| 2.4-4.0 s | copy | camera nearly still (text must be readable) |
| 4.0-5.2 s | detail / secondary | small pan or parallax shift |
| 5.2-6.0 s | CTA hold | camera stops |

## Common mistakes

- Fast zooms (1 -> 1.4) that feel like a slideshow transition.
- Camera still moving while text is being read.
- Random spins/flips between scenes.
- No depth: everything on one plane moving at the same speed.
- Cutting on a mid-transition frame.
- Ending on a moving frame instead of a held composition.

## Checklist

- [ ] One camera move per shot, slow and eased.
- [ ] Three depth planes with different parallax speeds.
- [ ] Text is stable while it is being read.
- [ ] Transitions are motivated and 0.3-0.6 s.
- [ ] Frame 0 is a composed poster frame.
- [ ] Final frame holds >= 1.2 s.
