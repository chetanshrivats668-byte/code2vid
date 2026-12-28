# Genre 11 — Corporate Motion Graphics

**Audience & expectations.** Employees, clients, stakeholders; they expect
clarity, brand consistency and professionalism — calm, not flashy.

**Visual style.** Brand colours, clean grids, simple geometric shapes, consistent
iconography, restrained motion, plenty of whitespace.

**Structure (15-60 s).** Context (what this is) → 3-5 key points (one per beat)
→ summary/CTA (where to learn more).

**Shots & camera.** Static layouts with animated elements; slow push-ins on key
numbers; no camera shake, no orbits.

**Rhythm & transitions.** 2-4 s per point; simple wipes or fades; consistent
transition language; hold the final card ≥ 2 s.

**Typography.** Brand font (or a clean sans), 2-3 sizes, left-aligned body,
consistent margins (8%), numbers large.

**Palette.** Brand primary + neutral background + one accent; 60-30-10; no
gradients beyond subtle brand ones.

**Audio.** Light corporate music, ducked under voice; −16 LUFS; no SFX unless
branded.

**Effects.** Simple reveals, counters, line draws, subtle glow on the accent;
no particles, no lens flares.

**Amateur mistakes.** Clip-art icons; inconsistent spacing; too many colours;
motion on every element; unreadable small text.

**Improve.** Align everything to an 8 px grid; cut to 3-5 points; unify icons;
check contrast (≥ 4.5:1 body); hold the final card.

**Implementation.**

```powershell
python scripts\render_html.py --html corporate.html --out corporate.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 30 --mode balanced `
  --contact-sheet sheet.jpg --key-frames keys
```

```js
const BEATS = { p1: 1.0, p2: 6.0, p3: 11.0, p4: 16.0, cta: 22.0 };
const b = C2V.core.beats(BEATS);
window.__seek = (ms) => { const t = ms / 1000; /* reveal points by b.p */ };
```

Components: `infographics.js`, `charts.js`, `kinetic-type.js`, `diagrams.js`.
Styles: `corporate.css`, `minimalist.css`.
