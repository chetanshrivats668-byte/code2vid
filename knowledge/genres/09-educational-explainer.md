# Genre 09 — Educational Explainer

**Audience & expectations.** Learners who want clarity; they expect one idea at
a time, visual proof, and a recap. Confusion is the only failure.

**Visual style.** Clean diagrams, consistent iconography, one accent colour for
the key idea, generous whitespace, readable type; motion that shows the concept.

**Structure (30-120 s).** Question (0-5 s) → 3-5 steps (one idea each, 8-20 s)
→ recap (5-10 s) → optional CTA.

**Shots & camera.** Diagrams, animated charts, labelled illustrations, simple
2D scenes; slow push-ins on the key element; no decorative camera moves.

**Rhythm & transitions.** One idea per shot; 2-4 s per beat; straight cuts or
simple wipes; hold the diagram while the narration explains.

**Typography.** One sans family, 2-3 sizes; labels ≥ 24 px at 1080p; numbers
large; consistent label placement; no text over busy areas.

**Palette.** Neutral background, one accent for the concept, muted secondary
colours; colour used semantically (same colour = same meaning).

**Audio.** Clear voice (−16 LUFS), light music ducked 10-12 dB, subtle SFX on
appearances; captions recommended.

**Effects.** Animated arrows, highlights, progressive reveals, simple morphs;
no flashy transitions.

**Amateur mistakes.** Too much text per frame; narration and visuals out of
sync; decorative motion; unexplained jargon; no recap.

**Improve.** Cut text 30%; one idea per shot; add a recap; label every element;
check read time (words × 0.25 + 0.4 s).

**Implementation.**

```powershell
python scripts\render_html.py --html explainer.html --out explainer.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 45 --mode professional `
  --contact-sheet sheet.jpg --key-frames keys
```

```js
const BEATS = { q: 0, step1: 5, step2: 15, step3: 25, recap: 35 };
const b = C2V.core.beats(BEATS);
window.__seek = (ms) => {
  const t = ms / 1000;
  step1.style.opacity = b.p(t, 'step1', 0.5);
  step2.style.opacity = b.p(t, 'step2', 0.5);
};
```

Components: `charts.js`, `diagrams.js`, `infographics.js`, `kinetic-type.js`.
