# Genre 01 — Product Advertisement

**Audience & expectations.** Buyers scrolling fast; they expect the product in
the first second, one clear benefit, and a call to action. Premium feel = restraint.

**Visual style.** Dark studio, single hero object, one accent colour, soft rim
light, shallow depth (blurred background), 2-4% grain, slow push-in.

**Structure (6 s, 9:16).** 0.0 product silhouette in darkness → 0.8 light
reveals form → 2.0 detail/feature beat → 3.6 headline + CTA → 4.8 hold to 6.0.

**Shots & camera.** One hero shot with a slow dolly (1.04-1.08) or a 3D
turntable (`assets/three/turntable.html`); one macro detail insert; no cuts
faster than 1 s.

**Rhythm & transitions.** 2-3 beats, straight cuts or a single light-leak;
never a different transition per cut.

**Typography.** One display family, 2-3 sizes, tight tracking on the headline,
verbatim copy, CTA in a pill or underlined; safe areas respected.

**Palette.** Near-black background, off-white text, one accent (product colour);
60-30-10 split.

**Audio.** Optional; if used: low pad + one accent hit on the reveal; −14 LUFS.

**Effects.** Rim light, soft glow on the accent, grain, vignette; no particles
unless they are the product story.

**Amateur mistakes.** Logo-first intro; five features in six seconds; spinning
camera; neon gradients; tiny unreadable copy; CTA that does not hold.

**Improve.** Move the product to frame 0; cut copy 20-30%; lengthen the CTA
hold; add one content-specific detail (a number, a material, a date).

**Implementation.**

```powershell
python scripts\render_html.py --html ad.html --out ad.mp4 --width 1080 --height 1920 `
  --fps 30 --duration 6 --mode professional --contact-sheet ad-sheet.jpg --key-frames keys
```

```js
const BEATS = { reveal: 0.8, detail: 2.0, cta: 3.6 };
const cam = C2V.camera('#stage', { move: 'dolly', amount: 0.06 });
window.__seek = (ms) => { const t = ms / 1000; cam.apply(t, 6); /* beats */ };
```

3D variant: `assets/three/turntable.html` (watch) or `gltf-viewer.html` (your GLB).
