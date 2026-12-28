# Genre 12 — Technology Launch

**Audience & expectations.** Early adopters and press; they expect a confident
reveal, one hero feature, clean specs, and a premium feel.

**Visual style.** Dark stage, cool accents (blue/cyan/violet), glass and metal
materials, precise typography, slow camera, subtle glow; 3D product or abstract
tech visuals.

**Structure (30-60 s).** Tease (silhouette/abstract, 0-5 s) → reveal (hero
product, 5-12 s) → 3 feature beats (12-35 s) → specs (35-45 s) → CTA (45-60 s).

**Shots & camera.** Slow dolly/orbit on the product; macro detail shots; abstract
tech backgrounds (particles, grids, light); rack focus between layers.

**Rhythm & transitions.** 3-5 s per beat; straight cuts or light-leak/zoom;
one accent hit per feature.

**Typography.** Modern sans, tight tracking on headlines, large numbers for
specs, one accent colour for highlights; verbatim copy.

**Palette.** Near-black, one cool accent, white text; glass/translucent panels.

**Audio.** Deep pad + soft pulse; accent hits on reveals; −14 LUFS; no clipping.

**Effects.** Glow, bloom, particles, light sweeps, depth-of-field blur, grain;
keep motion blur on fast moves.

**Amateur mistakes.** Feature list in tiny text; spinning product; neon overload;
no hero moment; specs unreadable.

**Improve.** One hero feature per beat; enlarge spec numbers; slow the camera;
add one accent hit per reveal; check contrast on dark backgrounds.

**Implementation.**

```powershell
python scripts\render_html.py --html launch.html --out launch.mp4 `
  --width 1920 --height 1080 --fps 30 --duration 45 --mode cinematic `
  --contact-sheet sheet.jpg --key-frames keys
```

3D variant: `assets/three/turntable.html` or `gltf-viewer.html` for the product;
`assets/three/logo-reveal.html` for the end card. Components: `glow.js`,
`particles.js`, `glass.js`, `lighting.js`.
