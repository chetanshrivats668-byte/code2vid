# code2vid Quality Playbook

Code-rendered visuals fail in predictable ways: everything centered, equal-weight boxes, tiny low-contrast text, linear lifeless motion, clipped copy, banded gradients. This playbook is the craft layer on top of working code. Read it before authoring, pull the relevant rules into your spec, and check the result against Section 5 before delivering.

**Core idea:** quality comes from *decisions*, not decoration. Pick one concept, one focal point, one accent, one motion idea per beat — then execute the details cleanly.

---

## 1. The five-minute spec (before writing render code)

Write this down in a comment at the top of the source file. It stops "random CSS" output and gives you something to QA against.

```
Deliverable : still | video | both
Canvas      : 1080x1350 (4:5) | 1920x1080 (16:9) | 1080x1920 (9:16) | ...
Timing      : 6.0 s @ 30 fps   (video only)
Audience    : who sees it, where (feed / slide / site hero / story)
Concept     : one sentence — the single idea a viewer should remember
Focal point : the one element the eye hits first
Copy        : headline / subhead / CTA / footnote — exact strings, verbatim
Palette     : background, surface, ink, muted, accent (5 values max)
Type        : display font + text font (must be installed locally)
Layers      : background / midground / foreground / overlay details
Beats       : 0.0 s establish · 0.6 s hero enters · 2.2 s copy · 4.5 s CTA hold
```

If the user gave no copy, write copy that is short, specific and idiomatic for their language. Avoid lorem ipsum and placeholder brackets in a deliverable. If the choice of language, brand, or key message would change the whole piece, ask once; otherwise choose a sensible default and state it in the final reply.

**Defaults when the user gave nothing:** poster 1080×1350 @2×; video 1920×1080, 6 s, 30 fps, H.264 CRF 17, no audio unless asked or clearly useful. Do not add audio just to add a track.

---

## 2. Image craft

### 2.1 Composition & visual hierarchy

- **One focal point.** Decide what the eye sees first (biggest contrast, largest scale, only accent color, or only human/face-like shape). Everything else is secondary or tertiary. Two competing heroes reads as noise.
- **Three levels max:** hero (40–65% of visual weight), support (20–40%), detail (≤15%). Vary size aggressively — a 2× jump reads as hierarchy; 1.2× reads as a mistake.
- **Grid and margins:** design on a 12-column or simple 6/8 px spacing scale. Keep key text and logos 5–8% inside the canvas edge. Only backgrounds and decorative shapes may bleed off-canvas. Nothing important within 4% of an edge.
- **Negative space is a feature:** aim for 30–40% empty/quiet area. Cramming is the #1 amateur tell. If something can be removed without losing meaning, remove it.
- **Alignment is visible even when viewers can't name it:** every element aligns to a grid line, to another element's edge, or to a deliberate center axis. Pick one axis (left-aligned editorial, or centered poster) and commit; don't mix.
- **Use placement with intent:** focal point near a rule-of-thirds intersection, or on a strong diagonal. Text block opposite the visual mass to balance it.
- **Group with proximity and containers:** related info sits close, with consistent gap. Unrelated groups get 2–3× more gap. Repeating a card or pill? Make spacing identical everywhere.
- **Depth:** separate background (atmosphere, gradient, big shapes), midground (main visual), foreground (hero type, cards, rim details). Overlap 1–2 elements across layers; flat non-overlapping layouts look like slideshows.

### 2.2 Color & light

- **60-30-10:** ~60% dominant background/field, ~30% secondary surface/text family, ~10% accent. One accent color used sparingly beats five colors used evenly.
- **3–5 colors max** derived from the same palette, plus neutrals. Build tints/shades or use `oklch()`/`hsl()`; avoid arbitrary saturated colors that don't relate.
- **Avoid pure `#000` and `#fff`:** use near-black (`#0B0E14`, `#101418`) and warm/cool off-white (`#F4F1EA`, `#F2F4F8`). It instantly looks more designed and reduces halation.
- **Contrast must be measured, not eyeballed:** body text ≥ 4.5:1 against its actual backdrop; large text (≥24px regular or ≥19px bold) ≥ 3:1; thin decorative lines need more contrast than you think. Muted text still needs to be readable — `#AAB3C2` on `#0B0E14` passes; `#5A6472` usually does not.
- **One light logic:** pick light direction (top-left is the calm default) and keep highlights on that side, shadows on the opposite. For glows, place the light source and let shadows fall away from it.
- **Gradients with care:** use 2–4 stops, slight hue shift (e.g., deep teal → ink blue), low-to-moderate saturation; mesh/radial glows at 10–25% opacity over dark fields look premium. Huge rainbow gradients look default-template.
- **Banding:** long, low-contrast gradients band in 8-bit. Add a 2–4% monochrome noise/grain layer and/or more gradient stops.
- **Semantic color:** if a color carries meaning (warning, success, category), keep it consistent across image and video.

### 2.3 Typography

- **Two families maximum:** one display face for headlines (tight, heavy, or serif/italic contrast) and one text face for everything else. A single family with weight contrast is also strong.
- **Use installed fonts.** Check with `document.fonts.check("700 100px 'Segoe UI'")` or PowerShell (`Get-ChildItem C:\Windows\Fonts`). Reliable Windows faces: Segoe UI, Arial, Georgia, Cambria, Consolas, Impact, Trebuchet MS, Palatino Linotype, Franklin Gothic. Georgia + Segoe UI, or Cambria + Segoe UI, make a clean serif/sans pairing. Avoid remote Google Fonts unless the user allows network access and you wait for load.
- **Modular scale:** pick 2–4 sizes with a ratio around 1.25–1.5 (e.g., 28 / 44 / 96 / 150). More than 4 sizes looks unplanned.
- **Line height:** display headlines 0.95–1.12; subheads 1.2–1.35; body 1.35–1.55.
- **Tracking:** tighten large display text (−0.02 to −0.045em); body 0; small uppercase labels +0.08 to +0.16em (kickers can go to 0.3em when short).
- **Measure:** body lines 35–75 characters; headlines 2–5 words per line, broken deliberately with `<br>` or `<span>` so no orphan word sits alone.
- **Never let text clip, overflow, or collide.** Leave breathing room around text; if the copy doesn't fit, tighten the copy or scale the type — do not shrink to 10px.
- **Optical details:** use `font-variant-numeric: tabular-nums` for figures; curly quotes and proper apostrophes; align mixed font sizes on a shared baseline; a single italic accent word in a different family is a cheap, effective editorial move.
- **Small-size test:** a thumbnail must be readable at 200–320px wide. If the headline turns to mush, it is too thin, too long, or too low-contrast.

### 2.4 Depth, texture, polish

- **Radius and stroke scale:** derive radii from one scale (e.g., 10 / 20 / 32 / 999) and stroke widths from 1 / 2 / 4. Same element type = same radius/stroke.
- **Layered shadows beat one big blur:** a tight contact shadow plus a wide ambient shadow, e.g. `0 2px 6px rgba(0,0,0,.35), 0 30px 70px rgba(0,0,0,.45)`. Tint shadows toward the background hue on dark scenes.
- **Rim light / inner highlight:** a 1px inset highlight (`inset 0 1px 0 rgba(255,255,255,.18)`) or a subtle top-left radial highlight makes flat shapes feel dimensional.
- **Grain and vignette are seasoning:** 2–4% grayscale noise at overlay/multiply and a soft radial vignette (8–18% darkening at corners) add analogue finish and kill banding. Above ~8% grain looks dirty.
- **Glow with restraint:** 1–2 glowing accents max, blurred and low opacity. Everything glowing = nothing glows.
- **Texture must support the concept:** code-drawn grids, dotted patterns, contour lines, halftone, blueprint marks, or paper grain all work; pick one texture language, not four.
- **Decorative elements earn their place:** every line, chip, star or number should guide the eye, group content, or add meaning. Delete filler.
- **Crisp rendering:** render stills at 2× device scale; render vector-ish shapes as DOM/SVG where possible; use `image-rendering` only for deliberate pixel art.

### 2.5 Four reliable style recipes (adapt, don't copy blindly)

| Direction | Palette | Type | Signature moves |
|---|---|---|---|
| **Premium dark launch** | ink `#0B0E14`, surface `#141A24`, off-white `#F4F1EA`, electric accent (lime/cyan/amber), muted `#AAB3C2` | Heavy sans display, tight tracking; uppercase micro-labels | Radial accent glow behind hero, one big dimensional orb/object with rim light + inner shadow, glass card, grain, 1–2 pill chips, generous margins |
| **Editorial / Swiss** | paper `#F3EFE6`, ink `#141414`, one primary accent (vermillion/cobalt), optional warm grey | Condensed/grotesk display + serif italic accent, or serif display + sans body | Visible grid or hairlines, oversized numerals, thick rules, asymmetric two-column layout, lots of white space, small-caps kicker |
| **Bold social thumbnail** | 2–3 high-contrast colors, near-black outline | Ultra-bold condensed sans, 1–4 words | Symbolic hero object at poster scale, thick offset outline/shadow, one badge or arrow, radial burst, readable at 200px, face optional |
| **Cinematic still** | Deep teal/indigo shadows, warm amber light, desaturated mids | Wide-tracked caps for title; serif or light sans | Layered silhouette landscape (SVG paths + blurred haze), rim-lit horizon, atmospheric perspective, letterbox, subtle grain + vignette, title lower-third |

### 2.6 Image self-review before calling it done

1. Squint or view at 25% — is there still one obvious focal point and clear reading order?
2. Is every text string fully visible, unwrapped badly, or colliding? Any widows/orphans?
3. Is the contrast of the smallest text still comfortable on the actual backdrop?
4. Are gaps, radii and alignments consistent? Anything 2px off?
5. Does it still read at 250px wide?
6. Is there at least one content-specific detail (a number, a place, a product shape) rather than generic decoration?
7. Any empty dead corner or overcrowded edge? Rebalance.

---

## 3. Motion craft (video)

### 3.1 Timeline architecture

- Write the whole video as a **pure function of time**: `window.__seek(ms)` sets every animated property for that instant from scratch. Never use `setTimeout`, `requestAnimationFrame` loops, `Date.now()`, or unseeded `Math.random()` for animation state — frame capture and scrubbing must be exact and repeatable.
- Structure beats explicitly: **establish → hero enters → supporting copy → detail/secondary motion → CTA hold**. Mark beat times in seconds in the spec and a comment block.
- **Frame 0 is the poster frame.** Many feeds autoplay muted and show the first frame as thumbnail. Compose it fully (background + hint of hero + readable context), not a blank screen.
- **Hold the end.** Final logo/CTA/message stays on screen ≥ 1.2 s (2 s is better for 6–8 s clips). Don't end on a mid-transition frame.
- **Duration discipline:** social/teaser 5–8 s is plenty; explainers 10–25 s. Cut dead air: every 0.5 s should change something visible or be a deliberate readable hold.
- **FPS:** 30 fps default; 60 fps for fast camera moves, particles, or fast type. Never below 24 for smoothness; 30 is the safe minimum.

### 3.2 Easing and timing

Linear motion is the most common "code animation" tell. Use a small easing vocabulary:

| Job | Curve | Typical duration |
|---|---|---|
| Element enters | `cubic-bezier(0.16, 1, 0.3, 1)` (expo-out) or `easeOutExpo` | 0.5–0.8 s |
| Element exits | `cubic-bezier(0.7, 0, 0.84, 0)` (expo-in) | 0.25–0.4 s |
| Move A→B / camera | `cubic-bezier(0.65, 0, 0.35, 1)` (in-out) | 0.5–1.2 s |
| Playful pop / badge | `cubic-bezier(0.34, 1.56, 0.64, 1)` (back-out), max 1.1–1.4 overshoot on scale | 0.35–0.6 s |
| Continuous drift, spin, shimmer | linear (or slow sine) | full clip |

- **Stagger** groups: 40–120 ms between siblings (title lines, cards, list items, particles). Reverse order on exit is optional; keep it short.
- **Overlap actions:** don't wait for one thing to fully stop before the next starts; start the next 100–200 ms before the previous settles — overlapping action reads as one fluid move.
- **Animate `transform` and `opacity`** (and `filter` sparingly), not `top/left/width/height`, so frames stay smooth and layout never reflows mid-shot.
- **Anticipation:** before a big pop or move, a small opposite move (scale 1 → 0.94 → 1.05 → 1) adds life. Keep it subtle; don't bounce everything.
- **Amplitude sanity:** entrance offsets of 20–90 px on a 1080-wide frame, not 500 px; scale changes of 0.9–1.1, not 0→1 every time. The exception is a deliberate full-screen wipe/reveal.

### 3.3 Principles that matter in 2D

- **Staging:** one main movement at a time. Background motion is slow and low-contrast; hero motion is quick and decisive; text motion is minimal so it stays readable.
- **Follow-through & overlapping action:** secondary elements (glow, shadow, particles, underline) lag the hero by 100–250 ms and settle a bit later.
- **Arcs:** elements moving across the frame follow a slight curved path (offset y by a sine of progress) instead of a ruler-straight slide.
- **Squash/stretch:** tiny scaleX/scaleY asymmetry (2–6%) on impacts makes shapes feel alive; skip it for typography and UI.
- **Exaggeration & appeal:** bigger contrast between fast and slow, small and large, dark and bright. Give the piece a personality adjective (calm, punchy, luxurious, playful) and let easing and pacing express it consistently.
- **Secondary motion:** slow background drift/push-in, pulsing glow at 0.5–1 Hz, floating specks, a sheen sweeping across a surface. Keep it quiet enough that it never competes with text.

### 3.4 Camera, depth, and transitions

- **Virtual camera:** slow push-in `scale(1 → 1.05…)` over the clip, or a gentle pan of 2–4% of the width. Ease in/out or linear — either way it must never distract. Avoid fast zooms unless the concept demands energy.
- **Parallax:** background 0.3×, midground 0.7×, foreground 1.0× of the camera movement. Even 10–30 px of differential sells depth.
- **Depth of field for code:** blur background shapes more than midground (`filter: blur(6–24px)`); keep hero and text crisp.
- **Transitions 0.3–0.6 s:** use match cuts (accent shape expands to fill screen, a rule grows into a divider, color wash), crossfades of the same element, or quick directional slides. Avoid random spins/flips between scenes; every transition should feel like the same visual system.
- **Scene continuity:** keep palette, type, and at least one recurring element across beats so the video feels like one piece.

### 3.5 Kinetic typography and copy timing

- **Read time:** words × 0.25 s + 0.4 s settle. Minimum hold 0.8 s for a short headline, 1.2–2 s for a CTA. When in doubt, hold longer and cut text.
- **Reveal patterns that look professional:** mask reveal (line inside `overflow:hidden`, child `translateY(105% → 0)` with expo-out, staggered 90–120 ms per line); tracked-in letters (`letter-spacing` from +0.06em → target with fade); scale-settle from 0.94 → 1 with fade. One pattern per piece, maybe two.
- **Reading order matches reveal order** (top→bottom, left→right). Don't animate the CTA before the headline.
- **Keep type stable once landed:** no wobble, no looping jitter on copy. Let the background carry ambient motion.
- **Never animate text through blurry mid-states** for long; if you use a blur-in, keep it ≤ 0.4 s and end at 0 blur.

### 3.6 Safe areas by format

| Format | Canvas | Keep critical text/logos inside |
|---|---|---|
| Landscape | 1920×1080 | 5% margin all sides; title-safe ~90% |
| Square | 1080×1080 | 6–8% margin |
| Vertical feed (TikTok / Reels / Shorts) | 1080×1920 | top 12%, bottom 25%, right 6% (UI overlays); put hero/CTA in the middle band |
| Story | 1080×1920 | top 14%, bottom 20% |

### 3.7 Audio (only when useful)

- Add audio when the brief asks for it (music, sound design, voiceover) or when it clearly lifts a promo clip. Otherwise deliver silent video — a bad synth bed is worse than none.
- Use user-provided or self-synthesized audio only; no copyrighted tracks or downloads. Simple self-synth: ffmpeg `sine`, `aevalsrc`, `anoisesrc` plus filters; keep it sparse and low in the mix.
- Levels: loudness around −14 to −16 LUFS integrated for social/web, true peak ≤ −1 dBTP; fade in 0.1–0.3 s, fade out 0.4–0.8 s. AAC 192 kbps, 48 kHz. Never clip.
- Sync key sound accents to visual beats (hero landing, logo snap); a soft whoosh on transitions is enough.

### 3.8 Looping clips

If the brief says loop: state at t=0 and t=end must match exactly (same positions, opacity, scale), use seamless periodic ambient motion (sine phases completing whole cycles), and make the last frame flow into the first. Verify by comparing frames at 0 and end.

---

## 4. Encoding and export quality

- **Stills:** render at 2× device scale (e.g., 1080×1350 → 2160×2700 PNG). Use PNG for crisp type/transparency; high-quality JPG (92+) when file size matters.
- **Video:** even dimensions (H.264 requirement); `libx264`, `-crf 16–18` (use 14–16 for large smooth gradients/dark scenes to avoid banding), `-preset slow` or `medium`, `-pix_fmt yuv420p`, `-movflags +faststart`. 1080p is the baseline; 4K only if asked or the source is real vector/DOM (render at 2160×3840 via `--width/--height`).
- **Frame count:** `round(fps × duration)`; verify with ffprobe that duration and resolution match the spec.
- **Do not upscale** a 720p render to 1080p in ffmpeg; re-render at the target size.
- **GIF** is a fallback only; prefer MP4 (smaller, smoother). If GIF is required, render 12–15 fps, 480–640 px wide, palettegen/paletteuse.
- **Stills from video:** use `--time <seconds>` with the renderer to export a key frame as PNG for thumbnails/posters.

---

## 5. Common defects → fixes

| Defect | Likely cause | Fix |
|---|---|---|
| Looks like a slide, not a poster | Equal sizes, centered stack, no overlap, no depth | Pick one hero, enlarge it 2×, overlap with a secondary shape, add background glow + grain, left-align most copy |
| Text clipped / overflow / ugly wrap | Copy too long or type too big for its box | Cut 20–30% of words, set explicit line breaks, reduce size to next scale step, widen box; never let it touch edges |
| Muddy or garish color | Too many hues, even distribution, pure black/white | Reduce to 3–5 colors, 60-30-10, near-black/off-white, one accent, tint shadows |
| Text hard to read | Low contrast over busy/gradient area | Add solid/semi-opaque plate, darken backdrop locally, raise text luminance or add subtle shadow (avoid glow on body copy) |
| Flat, cheap look | No texture/depth, default gradient | Add grain 2–4%, radial accent glow, layered shadows, rim highlight, vignette |
| Motion feels robotic | Linear easing, everything moves together, too fast | Apply easing table, stagger 40–120 ms, add slow ambient drift, hold end ≥1.2 s |
| Video looks stuttery | Too few frames for fast motion, huge jumps | 60 fps for fast moves, reduce travel distance, add motion blur or 1–2 in-between positions |
| Frames blank / inconsistent / flicker | Animation uses timers/random or assets not ready | Drive everything from `__seek(ms)`, seed RNG, await `document.fonts.ready` and image loads, pause/seek CSS animations |
| Gradient banding | 8-bit long gradient, no dither | More stops, add 2–4% noise layer, encode CRF 14–16, avoid very dark low-contrast gradients over full screen |
| Output looks blurry | Rendered small then upscaled, or wrong scale | Render at target pixel size (still 2×), avoid `transform: scale` on the root, use crisp SVG/text |
| End frame weak | No hold, cuts on transition, CTA missing | Hold final composition ≥1.2 s; end on logo + one CTA or message |
| Overcrowded | Too many features, chips, icons | Remove until 3 levels remain; group details into one card or footnote; increase whitespace |

---

## 6. Ready-to-paste motion helpers

```js
// Pure-function timeline helpers — call only from window.__seek(ms)
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const seg = (t, a, b) => clamp((t - a) / (b - a));          // 0..1 between a and b seconds
const lerp = (a, b, p) => a + (b - a) * p;
const mix = (t, a, b, from, to) => lerp(from, to, seg(t, a, b));

const easeOutExpo = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const easeInExpo = (x) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
const easeInOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOutBack = (x) => { const c1 = 1.4, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

// Staggered entrance: returns 0..1 eased progress for item i
const enter = (t, start, dur = 0.7, i = 0, stagger = 0.09) =>
  easeOutExpo(seg(t, start + i * stagger, start + i * stagger + dur));

// Deterministic pseudo-random (seeded), safe across frames
const rng = (seed) => () => {
  seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
  let x = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
  return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
};

// Typical usage inside window.__seek = (ms) => { const t = ms / 1000; ... }
const p = enter(t, 0.8, 0.8, 0);                 // hero entrance progress
hero.style.opacity = clamp(p * 1.5);
hero.style.transform = `translateY(${mix(t, 0.8, 1.6, 60, 0)}px) scale(${lerp(0.96, 1, p)})`;

// Ambient camera push-in over the full clip
stage.style.transform = `scale(${lerp(1, 1.06, easeInOutCubic(seg(t, 0, DURATION)))})`;
```

Remember: `window.__seek` must set **every** animated property on every call so the frame at time `t` is identical whether you seek forwards, backwards, or jump straight to `t`.
