# Genre 15 — Data Visualization Video

**Audience & expectations.** Viewers who need to understand numbers; they expect
accurate data, clear labels, honest scales, and a story the data supports.

**Visual style.** Clean charts, one accent for the key series, muted secondary
colours, large numbers, direct labels (no legend hunting), generous whitespace.

**Structure (15-60 s).** Question → chart appears (axes, then data) → highlight
the key series → annotate the insight → conclusion/CTA.

**Shots & camera.** Static chart with animated data; slow push-in on the key
value; no camera shake; one chart per beat.

**Rhythm & transitions.** 3-6 s per chart; data draws in 0.8-1.5 s; hold the
final value ≥ 2 s; straight cuts between charts.

**Typography.** Numbers large (hero), labels ≥ 24 px at 1080p, units always
shown, source line small but legible.

**Palette.** Neutral background, one accent for the highlighted series, muted
greys for context; semantic colour (same colour = same series).

**Audio.** Optional narration; light music ducked; −16 LUFS.

**Effects.** Bar growth, line draw, counter roll-ups, highlight boxes; no 3D
pie charts, no decorative particles.

**Amateur mistakes.** Truncated y-axis (misleading); unlabelled units; too many
series; rainbow palettes; data appearing all at once; invented numbers.

**Improve.** Start the y-axis at zero for bars; label directly; cut to one
series per chart; animate the draw; add the source line; verify every number.

**Implementation.**

```powershell
python scripts\render_html.py --html dataviz.html --out dataviz.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 30 --mode professional `
  --contact-sheet sheet.jpg --key-frames keys
```

```js
// bar growth with a counter
const p = C2V.core.ease.outCubic(C2V.core.seg(t, 1.0, 2.2));
bar.style.height = `${value * p}px`;
counter.textContent = Math.round(value * p).toLocaleString();
```

Components: `charts.js`, `infographics.js`, `kinetic-type.js`. Data must come
from the user or a cited source — never invent statistics.
