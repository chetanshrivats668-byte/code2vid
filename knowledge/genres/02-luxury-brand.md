# Genre 02 — Luxury Brand Film

**Audience & expectations.** Affluent buyers; they expect patience, craft and
restraint. Luxury is slow, dark, precise and quiet — never busy.

**Visual style.** Deep blacks, warm metallic highlights, generous negative space,
one object or one gesture per shot, film grain, long holds, minimal motion.

**Structure (15-30 s).** 0-3 s atmosphere (texture, light) → 3-8 s the object
revealed slowly → 8-15 s craft detail (macro) → 15-22 s brand line → 22-30 s
logo hold.

**Shots & camera.** Slow dolly or crane only (0.03-0.05 push); macro inserts;
rack focus between two depths; no handheld, no orbit spins.

**Rhythm & transitions.** 3-5 s per shot; dissolves 0.8-1.2 s or straight cuts;
fade to black at the end.

**Typography.** Serif display or refined sans, wide tracking on small caps,
one line at a time, generous margins (8-10%).

**Palette.** Black/charcoal, champagne/gold or silver accent, warm white text;
no saturated colours.

**Audio.** Sparse piano/pad, room tone, one soft accent; −16 LUFS; long fade out.

**Effects.** Grain 3-4%, vignette, soft glow on metal, subtle light sweep; no
particles, no lens flares.

**Amateur mistakes.** Fast cuts, spinning logos, neon colours, stock-looking
gradients, text crowding the frame, loud music.

**Improve.** Lengthen holds; remove one element per shot; darken the background;
slow every move by 30%; check the logo hold ≥ 2 s.

**Implementation.**

```powershell
python scripts\render_html.py --html luxury.html --out luxury.mp4 --width 1920 --height 1080 `
  --fps 24 --duration 20 --mode cinematic --contact-sheet sheet.jpg
```

```js
const cam = C2V.camera('#stage', { move: 'dolly', amount: 0.04, ease: C2V.core.ease.inOutSine });
const tr = C2V.transition('#sceneA', '#sceneB', { kind: 'crossfade' });
window.__seek = (ms) => { const t = ms / 1000; cam.apply(t, 20); tr.apply(t, 8, 1.0); };
```

3D variant: `assets/three/logo-reveal.html` with a gold material and slow dolly.
