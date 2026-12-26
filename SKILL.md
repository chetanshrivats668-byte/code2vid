---
name: code2vid
description: Make images and videos by writing code and rendering it, with no image or video generation model. Use this whenever the user asks for a picture, poster, thumbnail, social post, banner, logo animation, explainer, intro, motion graphic, animated chart, GIF or MP4, even if they only say "make me an image" or "make a video" and never mention code.
---

# code2vid

You make visuals by writing a scene in HTML, CSS, SVG and JavaScript, then rendering it with
`scripts/render.py` into PNG, JPG, MP4, WebM or GIF. Do not call an image or video generation
model. Code gives exact text, exact brand colors, repeatable output and edits that change only
what was asked.

Code is strong at typography, layout, diagrams, charts, UI, geometric and flat illustration,
particles, shaders and 3D shapes. It is weak at photorealistic people, animals and places. If
the request needs those, say so before starting, then offer a stylized version or ask for real
photos to place in the scene.

## Requirements

Python 3.9+, `ffmpeg`, and `pip install pillow playwright && playwright install chromium`.
Paths below are relative to this skill's folder.

## Workflow

1. **Write a short brief.** Purpose, audience, where it will be shown (which fixes the size),
   the one message, the mood, and any exact text, brand colors, logo or audio supplied. Ask
   only if a missing answer would change the whole result. Otherwise choose and say what you
   chose. Never invent facts, prices, statistics or quotes to fill space.
2. **Read `references/quality.md`** and decide palette, type and composition before coding.
3. **For video, write a beat sheet**: time range, what is on screen, what moves. See the
   timing rules in `references/quality.md`.
4. **Copy `assets/scene.html`** into a new project folder and build the scene there. Keep
   fonts and images in that folder. For depth, lighting, texture, 3D or characters, read
   `references/techniques.md`.
5. **Check:** `python scripts/render.py project/scene.html --check`. Fix every ERROR. Fix each
   WARN, or confirm by looking that it is intended (for example text still sliding in).
6. **Look at it:** `python scripts/render.py project/scene.html --sheet 12 -o sheet.png`
   (`--still 0 -o frame.png` for an image), then open the file and view it. The check cannot
   judge taste, and it cannot see text drawn on a canvas.
7. **Critique and revise** using the review list in `references/quality.md`. Do at least one
   full revision; a first render is a draft. View single frames at full size where the sheet
   is too small to judge.
8. **Render the final file**, then report the path, size, length, the choices you made and
   anything left unfinished. If you cannot view images, say the output was not visually
   reviewed.

```bash
python scripts/render.py project/scene.html --still 0 -o poster.png --scale 2
python scripts/render.py project/scene.html -o video.mp4 --motion-blur 4
python scripts/render.py project/scene.html -o video.mp4 --audio music.mp3
python scripts/render.py project/scene.html -o loop.gif --width 800 --height 450 --fps 20
```

`--width` and `--height` change the canvas, not the layout's pixel values. To resize a
finished design, keep its size and use `--scale` (0.5 halves it). For another aspect ratio,
lay the scene out again.

## The one rule that makes rendering work

The renderer jumps to a time `t`, takes a screenshot, and repeats. So the picture at `t` must
depend only on `t`.

- Define `window.SCENE = {width, height, fps, duration}` and `window.renderFrame(t)`.
- Compute positions from `t`. Do not add to them frame by frame.
- Do not use `setTimeout`, `setInterval`, `requestAnimationFrame`, `Date.now()`, CSS
  transitions or `<video>` elements. Their timing is not controlled by the renderer.
- Use `seeded()` instead of `Math.random()`.
- For simulations, precompute all states at load, or recompute from t=0 inside `renderFrame`.
- For async loading, set `window.sceneReady` to a promise.
- CSS `@keyframes` are seeked automatically and are fine.

Web requests are blocked by default so renders are repeatable. Save assets into the project
folder and use relative paths. Use only assets the user supplied or that are licensed for
this use.

## Common sizes

| Use | Size |
|---|---|
| YouTube, slides, landscape video | 1920x1080 |
| Reels, Shorts, Stories | 1080x1920 |
| Square post | 1080x1080 |
| Portrait feed post | 1080x1350 |
| Thumbnail | 1280x720 |
| A4 poster at 300 dpi | 1240x1754 with `--scale 2` |

## Example

Request: "Make a 6 second intro for my cooking channel, Spice Route."

Brief: 1920x1080, warm and lively, one message (the channel name). Beats: 0-1.5s spice
colored shapes sweep in, 1.5-3s the name builds word by word, 3-6s tagline and a slow
push-in, holding still enough to read. Then scene, check, sheet, revise, render.
