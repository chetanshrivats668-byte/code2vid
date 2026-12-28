---
name: code2vid
description: |
  Generate original images and videos by writing code and rendering them locally (HTML/CSS/SVG/Canvas/WebGL/Three.js, Python Pillow, FFmpeg) AND edit user-provided footage, images and audio with a JSON timeline engine — never by calling AI image or video generation models. Use this skill when the user says "code2vid", asks to "make an image with code", "render a poster/thumbnail/illustration", "make a code-generated video", "programmatic animation", "procedural art", "render it yourself without an image generator", "edit my footage", "cut this video", "add captions/subtitles", "color grade this clip", "make a product ad / explainer / reel / montage", or wants deterministic, editable, reproducible visuals; also triggers on "用代码生成图片/视频". Do NOT use when the user explicitly wants an AI image/video generation model or AI photo editing, or for document deliverables such as PDF, PPTX, or DOCX.
---

# code2vid

Turn a creative brief into a **rendered image or video** by authoring code and executing it —
or by editing real footage through a reproducible JSON timeline. The code is the renderer; the
rendered file plus its source are the deliverable.

**A task is not done because the code ran. It is done when the rendered file has been inspected
and matches the brief.**

## Core contract

- The visual comes from code you write and execute: HTML/CSS/JS, SVG, Canvas, WebGL, Three.js,
  Pillow, FFmpeg. Never call image/video generation tools (`gen_images`, `image_synthesize`,
  `gen_videos`, text-to-video APIs, AI photo editors) or pull stock images from the web.
- Deliver the source next to the artifact so the user can change copy, colours, assets and timing
  and re-render with one command.
- Code excels at graphic, editorial, illustrative, typographic and motion-graphics work. Do not
  promise photorealism a procedural render cannot reach; offer a stylised alternative instead.
- User-provided assets (logo, fonts, photos, footage, audio) are welcome. Keep them local so
  renders are deterministic.
- **Two engines, one skill:** the *scene renderer* (`render_html.py`) creates original visuals;
  the *timeline renderer* (`render_timeline.py`) edits footage, images, text and audio. They
  compose: render a scene to MP4, then use it as a clip in a timeline.

## Route the task first

| The user wants... | Engine | Start with |
|---|---|---|
| Poster, thumbnail, illustration, logo, diagram, chart | scene renderer (HTML/SVG/Canvas) | workflow below |
| Motion graphics, kinetic type, explainer, promo, 3D scene | scene renderer (+ `assets/three/` for 3D) | workflow below |
| Edit my footage: cut, trim, arrange, transitions, titles, captions, grade, mix | timeline renderer | `knowledge/06-timeline-engine.md` |
| Both (footage + original graphics) | timeline renderer + scene clips | `knowledge/06-timeline-engine.md` |
| Analyze a clip before editing | `scripts/media_analyze.py` | `knowledge/03-media-analysis.md` |

## The workflow (follow all 12 steps)

1. **Understand the request.** Deliverable (still / video / both), canvas, exact copy, brand assets,
   reference images or videos, duration/fps, audience and where it will be shown. Resolve from
   context first; ask once only if a missing answer would change the whole piece. Never invent facts,
   prices or statistics.
2. **Review supplied visual references.** For local image/video files, create a contact sheet with
   `scripts/reference_media.py` and inspect it. Use references to guide composition, colour, pacing
   and visual language. Treat them as source assets only when the user asks to include them.
3. **Choose the visual style.** Pick one primary style from `references/styles.md` (18 presets in
   `assets/styles/*.css`), optionally one secondary influence. Write it in the spec comment.
4. **Plan the composition / storyboard.** Write the 5-10 line spec at the top of the source:
   concept, focal point, exact copy, palette (<= 5 colours), display + text font, layers, and for
   video the beat times. Template: `references/quality-playbook.md` §1.
5. **Select the rendering technology.** Use the table below. Do not reach for WebGL/Three.js unless
   the concept genuinely needs 3D.
6. **Read the relevant references.** Only the ones you need (see the map at the bottom). Do not
   read everything up front.
7. **Generate the scene code.** Deterministic: `window.__seek(ms)` as a pure function of time, seeded
   randomness, installed fonts, tokens in `:root`. Reuse `assets/components/*.js` where they fit.
8. **Render preview frames.** A still, or a contact sheet + key frames for video. Use `--mode fast`
   while iterating.
9. **Inspect the actual output.** Open the PNG / contact sheet / key frames with the image tool.
   Run `scripts/qa_check.py`. If you cannot see images, say so and rely on the automated checks.
10. **Fix and re-check.** List concrete defects, fix the highest-impact one, re-render, re-check the
   whole frame. Bounded: stop when no P0/P1 remains or after **3 passes** with no meaningful gain.
11. **Render the final deliverable.** Final mode, final resolution, final encode.
12. **Verify against the request.** Re-read the brief: copy verbatim? size? duration? fps? audio?
    Then deliver with specs, the re-render command, assumptions and an honest note on what was
    inspected.

## The workflow — footage editing (12 stages)

Full detail: `knowledge/06-timeline-engine.md`, `knowledge/05-editing-theory.md`.

1. **Brief** — audience, platform, duration, aspect, tone, assets (`knowledge/01-creative-brief.md`).
2. **Media analysis** — `media_analyze.py` on every source: fps/VFR, exposure, loudness, scenes,
   black/freeze/silence (`knowledge/03-media-analysis.md`).
3. **Creative plan** — beat sheet, shot list, palette, typography, audio plan.
4. **Rough cut** — `timeline.py new` + clips in story order; validate; render `--mode fast`.
5. **Fine cut** — trim to motion, J/L cuts, pacing (`knowledge/05-editing-theory.md`).
6. **Motion design** — titles/overlays as text/image tracks or rendered scene clips.
7. **VFX** — effects only where required (`knowledge/15-masking-and-tracking.md`, `16-compositing.md`).
8. **Colour** — correct, match shots, then grade (`knowledge/19-color-science.md`, `20-color-grading.md`).
9. **Sound** — levels, ducking, loudness (`knowledge/21-audio-mixing.md`).
10. **Inspection** — `inspect_video.py` + contact sheet + key frames + close-ups.
11. **Refinement** — fix the highest-impact defect, re-render only the affected section.
12. **Final export** — profile render, ffprobe verification, honest report.

## Choose the renderer

| Artifact | Stack | Why |
|---|---|---|
| Poster, thumbnail, social card, editorial layout, typographic art, UI-like illustration | HTML + CSS + inline SVG -> PNG at 2x | fast layout, real text wrapping, gradients, filters, fonts |
| Logo, icon, diagram, line art, scalable illustration | SVG (inline or standalone `.svg`) -> PNG | crisp vectors, tiny source, easy recolouring |
| Generative pattern, particles, procedural raster, data-driven art | Canvas 2D in HTML, or Pillow | direct pixel control, seeded randomness |
| Motion graphics, kinetic typography, explainer, promo clip | HTML/CSS/JS timeline (`window.__seek(ms)`) -> frames -> ffmpeg | exact frame control, no dropped frames, editable timing |
| 3D product / logo / exploded view / flyby / GLB model | Three.js templates in `assets/three/` (vendored, offline) | PBR materials, real camera, deterministic seek |
| Math / technical animation | Manim only if already installed, else Canvas/JS | purpose-built, but not worth installing for one clip |
| Edit footage, images, text, audio (cut/trim/transitions/captions/grade/mix) | `scripts/render_timeline.py` + timeline JSON | reproducible edit, ffmpeg quality, verification |
| Final encode, audio, GIF/WebM | FFmpeg | reliable, high-quality, scriptable |

Details, templates, Pillow fallback and audio recipes: `references/render-recipes.md`.

## Quality modes

`--mode` sets production defaults (explicit flags override it). Modes change the *workflow*, not
just resolution — see `references/quality-modes.md`. Both spellings are accepted:
`fast`/`FAST`, `balanced`/`BALANCED`, `professional`/`pro`/`PRO`, `cinematic`/`extreme`/`EXTREME`.

| Mode | Use when | Stills | Video | Workflow |
|---|---|---|---|---|
| `fast` (FAST) | iterating, drafts | scale 1.5, CRF 20 | veryfast, JPEG q90 | 1 preview pass, automated QA only |
| `balanced` (BALANCED) | default deliverable | scale 2, CRF 17 | medium, JPEG q95 | 1-2 passes, QA + visual check |
| `professional` (PRO) | client-facing | scale 2 + supersample 2, CRF 15 | slow, supersample 2 | 2-3 passes, QA + key frames |
| `cinematic` (EXTREME) | hero piece | scale 2 + supersample 2, CRF 14 | slow, supersample 2, motion blur 4 | 3 passes, key frames at every beat |

## Renderer quick reference

`<skill-dir>` is the folder containing this SKILL.md.

```powershell
# still (2x by default -> 2160x2700 for a 1080x1350 canvas)
python "<skill-dir>\scripts\render_html.py" --html poster.html --out poster.png --width 1080 --height 1350

# video + QA artifacts
python "<skill-dir>\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --fps 30 --duration 6 `
  --contact-sheet teaser-contact.jpg --key-frames keys --metadata teaser.json

# automated QA (exit 1 on a P0)
python "<skill-dir>\scripts\qa_check.py" --html teaser.html --width 1080 --height 1920 --duration 6 --out teaser.mp4

# footage edit: analyze -> timeline -> render -> inspect
python "<skill-dir>\scripts\media_analyze.py" --input clip.mp4 --out analysis.json --contact-sheet clip-sheet.jpg
python "<skill-dir>\scripts\timeline.py" validate project.json
python "<skill-dir>\scripts\render_timeline.py" --timeline project.json --out final.mp4 `
  --profile youtube-1080p --contact-sheet sheet.jpg --metadata report.json
python "<skill-dir>\scripts\inspect_video.py" --input final.mp4 --contact-sheet sheet.jpg --closeups crops
```

Useful flags: `--mode`, `--time <s>` (still from a timeline), `--supersample N`, `--motion-blur N`,
`--workers N|auto`, `--cache-dir DIR`, `--transparent`, `--audio file.wav` (repeatable),
`--strict`, `--json`, `--metadata PATH`, `--allow-net`, `--asset-root DIR`.
Full list: `render_html.py --help` and `references/render-recipes.md`.

**User-provided reference media:** build an inspection sheet from one or more local images/videos:

```powershell
python "<skill-dir>\scripts\reference_media.py" `
  --reference moodboard.png --reference sample-clip.mp4 --out reference-sheet.jpg
```

Video references are sampled evenly (6 frames by default). This sheet is for inspection; the
reference files are not added to the rendered scene automatically.

**Motion velocity:** use `C2V.core.velocity.bezier(x1, y1, x2, y2)` for editable CSS-style timing
curves. `C2V.core.velocity.speedAt(curve, progress, distance, duration)` reports the approximate
instantaneous speed in scene units per second for inspecting or tuning a move.

**Music sync:** analyze a user-provided audio track and review the onset candidates before setting
scene beats:

```powershell
python "<skill-dir>\scripts\music_sync.py" --audio track.wav --out music-sync.json
```

Use selected `onsets_seconds` as scene beat times, then pass the same track to `render_html.py`
with `--audio track.wav`. Onset detection is a guide; check the markers against the actual music.

**Scene contract (video):** the page is exactly `--width x --height` CSS px; expose
`window.__seek(ms)` that sets every animated property from scratch; optional `window.__ready`
(Promise). CSS/Web Animations and SVG SMIL are paused and seeked automatically.

**Components:** `<script src="/__skill__/components/timeline.js"></script>` (load first), then any
of the 20 modules in `assets/components/`. Index and pitfalls: `references/components.md`.

**Styles:** `<link rel="stylesheet" href="/__skill__/styles/premium-product.css">` gives you
`--bg --ink --accent --font-display --ease-out --grain ...`. Guide: `references/styles.md`.

**3D templates:** `assets/three/turntable.html`, `logo-reveal.html`, `exploded-view.html`,
`flyby.html`, `gltf-viewer.html` (GLB/glTF models — set `window.C2V_CONFIG.model`). Three.js r170
is vendored under `assets/vendor/` (offline, MIT). Render them with `render_html.py` like any scene.

**Timeline engine:** `scripts/timeline.py` (schema, validate, trim/split/move/duplicate/speed) and
`scripts/render_timeline.py` (multi-track video/audio/image/text, transitions, effects, ducking,
subtitles, export profiles, ffprobe verification). Schema and examples: `knowledge/06-timeline-engine.md`.

**Colour / audio / subtitle tools:** `scripts/color_tools.py` (histogram, waveform, parade,
vectorscope, shot match), `scripts/audio_tools.py` (loudness, waveform, chain recipes),
`scripts/subtitles.py` (SRT/VTT validate, shift, rescale, ASS burn-in).

## Quality rules that move the needle

Full rationale, style recipes, easing table and defect->fix table: `references/quality-playbook.md`.

**Composition & hierarchy** — one focal point; three weight levels (hero / support / detail) with
~2x scale jumps; 5-8% safe margins; 30-40% quiet space; align to a grid; build depth with
background -> midground -> foreground overlap; delete anything that does not guide the eye.

**Colour & light** — 60-30-10, 3-5 core colours, one accent; near-black and off-white, not
`#000`/`#fff`; measured contrast (body >= 4.5:1, large >= 3:1); one light direction; layered tinted
shadows; rim highlight; 2-4% grain + soft vignette; 1-2 glows max.

**Typography** — two families max; 2-4 sizes on a 1.25-1.5 scale; display line-height 0.95-1.12,
body 1.35-1.55; tighten display tracking (-0.02 to -0.045em), letterspace small caps (0.08-0.16em);
deliberate line breaks; no widows, clipping or collisions; every string verbatim.

**Detail & finish** — one radius/stroke/spacing scale (8 px base); identical components look
identical; one content-specific detail (a number, product shape, place, date); one texture language.

**Motion** — frame 0 is a composed poster frame; final CTA/logo holds >= 1.2 s; no dead air; ease
everything (enter `cubic-bezier(0.16,1,0.3,1)` 0.5-0.8 s, exit `cubic-bezier(0.7,0,0.84,0)`
0.25-0.4 s, moves `cubic-bezier(0.65,0,0.35,1)`); stagger 40-120 ms; animate `transform`/`opacity`;
one hero move at a time; slow push-in 1 -> 1.05-1.06; transitions 0.3-0.6 s; read time =
words x 0.25 s + 0.4 s; 9:16 safe areas top 12% / bottom 25% / right 6%; <= 3 flashes/second.

**Audio** — only when requested or clearly useful; self-synthesized or user-provided; AAC 192 kbps
48 kHz, about -14 to -16 LUFS, peak <= -1 dBTP, fade in/out.

**Encoding** — stills 2x device scale PNG (or JPG >= 92); video even dimensions, `libx264`,
CRF 16-18 (14-16 for dark smooth gradients), `yuv420p`, `+faststart`; never upscale a low-res render.

**Editing** — cut on motion; one idea per cut; J/L cuts for sound; straight cuts before animated
transitions; match shots before grading; duck music under voice; captions <= 20 chars/s.

## Reference map (progressive disclosure)

Read only what the task needs. `knowledge/` holds the professional editing deep-dives (16-section
format); `references/` holds operational docs and craft guides; `knowledge/genres/` holds 15
genre playbooks.

| When you need... | Read |
|---|---|
| creative brief, storytelling, media analysis | `knowledge/01-creative-brief.md`, `02-storytelling.md`, `03-media-analysis.md` |
| editing theory, timeline engine, cuts & transitions | `knowledge/05-editing-theory.md`, `06-timeline-engine.md`, `07-cuts-and-transitions.md` |
| animation curves, camera, masking, compositing | `knowledge/08-animation-curves.md`, `13-cinematic-camera.md`, `15-masking-and-tracking.md`, `16-compositing.md` |
| colour science, grading, audio, beat sync, subtitles | `knowledge/19-color-science.md`, `20-color-grading.md`, `21-audio-mixing.md`, `22-beat-synchronization.md`, `23-subtitles.md` |
| temporal consistency, self-correction | `knowledge/25-temporal-consistency.md`, `27-self-correction.md` |
| genre playbooks (15) | `knowledge/genres/01-product-advertisement.md` ... `15-data-visualization.md` |
| craft rules, spec template, easing, defect->fix | `references/quality-playbook.md` |
| commands, templates, Pillow fallback, audio, troubleshooting | `references/render-recipes.md` |
| the inspection loop and delivery gate | `references/qa-checklist.md` |
| what `--mode` changes | `references/quality-modes.md` |
| style presets and how to combine them | `references/styles.md` |
| component APIs and pitfalls | `references/components.md` |
| typography, colour, composition, grid | `references/design/typography.md`, `color.md`, `composition.md`, `grid-spacing.md` |
| branding, logos, icons | `references/design/branding.md` |
| camera, framing, lighting | `references/design/cinematography.md`, `lighting.md` |
| animation, motion graphics, storyboard | `references/design/animation-principles.md`, `motion-graphics.md`, `storyboarding.md` |
| 2D/3D technique choice | `references/design/graphics-2d-3d.md` |
| charts, infographics, explainers | `references/design/data-visualization.md`, `educational-animation.md` |
| characters, product ads, generative art | `references/design/character-animation.md`, `product-ads.md`, `generative-art.md` |
| shaders, effects, sound | `references/design/shaders-vfx.md`, `sound-design.md` |
| accessibility, quality scoring | `references/design/accessibility.md`, `visual-quality.md` |
| sandboxing and limits | `references/security.md` |
| Windows/macOS/Linux specifics | `references/platform-notes.md` |
| which agents were tested | `references/agent-compatibility.md` |

## Output contract

- **Files in the working directory** (names derived from the brief):
  - `<slug>.png` and/or `<slug>.mp4`
  - source: `<slug>.html` (or `.py` / `.svg` / project folder)
  - video QA: `<slug>-contact.jpg`, `keys/` (optional but recommended)
- **Footage-edit projects** (only the parts that apply):
  - `output/final.mp4`, `output/thumbnail.png`, `output/source/` (timeline JSON + scene sources),
    `output/project.json` (timeline), `output/creative-brief.json`, `output/previews/`
    (contact sheet, keyframes, closeups), `output/subtitles/`, `output/audio/`,
    `output/quality-report.json`, `output/render-report.json`
- **Final reply:** lead with the delivered files; one line of specs per file (pixel size,
  duration/fps, codec); the exact re-render command; assumptions (invented copy, chosen palette,
  silent video); an honest note on what was inspected or remains imperfect; 2-3 editable knobs
  (e.g. "headline is `.headline` in `poster.html`; accent is `--accent`; beats are in `BEATS`").

## Failure handling

- **Playwright missing** -> manual Chrome/Edge headless still command or the Pillow route
  (`references/render-recipes.md`). Ask before installing packages.
- **ffmpeg missing** -> stills still render; for video use `--frames-dir` and report the frames plus
  the exact encode command. Ask before installing ffmpeg.
- **Browser won't launch** -> try `--browser msedge` / `--browser chromium` / `--browser-path`.
- **`E_NO_SEEK`** -> the page has no `__seek`, no CSS/Web Animations and no SVG SMIL. Add `__seek`.
- **`E_PAGE_ERROR`** -> a JS exception or `__seek` threw. Fix the script; `--strict` makes it fatal.
- **Blank / stale / flickering frames** -> assets not ready or animation tied to wall-clock time.
  Await fonts/images via `window.__ready`, drive everything from `__seek(ms)`, seed randomness.
- **Missing font / tofu** -> the family is not installed. Verify with `document.fonts.check`,
  switch to an installed face (Segoe UI, Arial, Georgia, Cambria, Impact, Consolas on Windows).
- **Text overflow or collision** -> cut copy 20-30%, set deliberate line breaks, step down one type
  size, or widen the box. Never shrink below legible or let text touch the edge.
- **Render too slow** -> `--mode fast`, draft at 720p/30 fps, `--workers auto`, `--cache-dir`,
  reduce particle counts and blur radii on full-frame layers.
- **Banding in dark gradients** -> add 2-4% grain, more gradient stops, encode CRF 14-16.
- **Timeline validation errors** -> `timeline.py validate project.json`; fix `E_*` (overlap, missing
  source, transition duration) before rendering.
- **Timeline render verification fails** -> read `VERIFY ISSUE` in the report (size/duration
  mismatch); check profile vs. timeline canvas and clip durations.
- **No feasible visual** -> say what code rendering cannot do (e.g. photoreal portraits) and offer
  the closest graphic direction; never silently call an image model.

## Platform notes

- Windows: PowerShell, `python` (not `python3`), quote paths with spaces, `$env:TEMP` for scratch.
- macOS/Linux: `python3`; the script arguments are identical.
- Chrome/Edge are found automatically (Chrome -> Edge -> bundled Chromium). `--browser-path` forces
  an executable.
- More: `references/platform-notes.md`.

## Example

**Input:** "Make a 1080x1350 launch poster and a 6-second vertical teaser for my fictional coffee
brand Ember & Oak — code-rendered, no AI image generator."

**Output:**
- `ember-oak-poster.png` — 2160x2700 (1080x1350 @2x): dark ink field, single lime "roasted orb" hero
  with rim light, heavy display headline with a serif italic accent word, subhead, pill CTA, 3% grain.
- `ember-oak-teaser.mp4` — 1080x1920, 6.0 s, 30 fps, H.264 yuv420p CRF 17: slow push-in, orb settles,
  headline mask-reveals at 0.8 s, subhead 1.6 s, CTA pops 2.4 s and holds to 6 s;
  `ember-oak-contact.jpg` + `keys/` for QA.
- Sources `ember-oak-poster.html`, `ember-oak-teaser.html`; re-render commands as above; poster,
  contact sheet and end-frame key frame inspected before delivery.

**Footage example:** "Cut my 3 clips into a 12-second vertical reel with captions and music."

**Output:** `output/final.mp4` (1080x1920, 12.0 s, 30 fps, H.264, AAC 192k, −14 LUFS),
`output/project.json` (timeline), `output/previews/contact-sheet.jpg`, `output/subtitles/subs.srt`,
`output/render-report.json`; re-render: `python scripts/render_timeline.py --timeline output/project.json
--out output/final.mp4 --profile vertical-1080p`; assumptions and inspection notes in the reply.
