# Genre 10 — Mathematical Animation

**Audience & expectations.** Students and enthusiasts; they expect correctness,
clarity, and beauty in the math — every element labelled, every step motivated.

**Visual style.** Dark or light canvas, precise geometry, one accent for the
active element, smooth continuous motion, equations typeset cleanly.

**Structure (30-180 s).** Setup (what we will show) → construction (step by
step, one transformation at a time) → result (the theorem/identity) → optional
generalisation.

**Shots & camera.** Static frame with animated elements; slow push-in on the
result; no cuts inside a construction; zoom to detail only when it clarifies.

**Rhythm & transitions.** One transformation per beat (2-5 s); hold the result
≥ 2 s; straight cuts between sections.

**Typography.** Math in a serif/italic style, labels in sans; consistent
notation; equations revealed term by term; no overlapping labels.

**Palette.** High contrast, semantic colour (same colour = same quantity);
avoid rainbow palettes.

**Audio.** Optional narration; soft music ducked; −16 LUFS.

**Effects.** Progressive drawing (stroke-dashoffset), morphs, particle trails
for paths, glow on the active element; no decorative noise.

**Amateur mistakes.** Wrong math; too many elements at once; unlabelled axes;
motion that hides the logic; equations appearing all at once.

**Improve.** Verify the math numerically; reveal one term per beat; label every
element; hold the result; check label collisions with `qa_check.py`.

**Implementation.**

```powershell
python scripts\render_html.py --html math.html --out math.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 30 --mode professional `
  --contact-sheet sheet.jpg --key-frames keys
```

```js
// progressive curve drawing
const p = C2V.core.ease.inOutCubic(C2V.core.seg(t, 2, 6));
path.style.strokeDashoffset = String(LEN * (1 - p));
// exact values from math, not approximations
const y = (x) => Math.sin(x) * Math.exp(-0.2 * x);
```

Components: `math.js`, `charts.js`, `diagrams.js`. Manim is optional if already
installed; otherwise Canvas/SVG in the scene renderer is the default.
