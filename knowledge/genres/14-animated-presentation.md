# Genre 14 — Animated Presentation

**Audience & expectations.** Meeting or conference viewers; they expect clear
slides, readable text, and a presenter-friendly pace — nothing that distracts.

**Visual style.** Clean slides, consistent grid, one accent, simple diagrams,
large readable type, minimal motion.

**Structure (per slide 5-15 s).** Title slide → agenda → 3-6 content slides
(one point each) → summary → contact/CTA.

**Shots & camera.** Static slides with animated elements; simple transitions
between slides; no camera moves.

**Rhythm & transitions.** 5-15 s per slide; simple fades or slides; hold each
slide long enough to read (words × 0.25 + 0.4 s).

**Typography.** One sans family, 2-3 sizes; body ≥ 24 px at 1080p; left-aligned
text; consistent margins; no more than 6 lines per slide.

**Palette.** Brand colours, neutral background, one accent; high contrast.

**Audio.** Optional voice-over; light music ducked; −16 LUFS.

**Effects.** Simple reveals, counters, line draws; no particles or flashy
transitions.

**Amateur mistakes.** Text walls; tiny fonts; inconsistent layouts; motion on
every element; slides that change before they can be read.

**Improve.** Cut text to 6 lines; enlarge body text; unify layout; add a summary
slide; check read time per slide.

**Implementation.**

```powershell
python scripts\render_html.py --html deck.html --out deck.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 120 --mode balanced `
  --contact-sheet sheet.jpg --key-frames keys
```

```js
const SLIDES = [0, 8, 20, 32, 44, 56, 68, 80];   // slide start times
window.__seek = (ms) => {
  const t = ms / 1000;
  const idx = SLIDES.filter((s) => t >= s).length - 1;
  slides.forEach((el, i) => { el.style.opacity = i === idx ? '1' : '0'; });
};
```

Components: `infographics.js`, `charts.js`, `diagrams.js`, `kinetic-type.js`.
