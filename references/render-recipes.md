# code2vid Render Recipes

Pipelines, commands, fallbacks and troubleshooting. Commands are shown in PowerShell (win32); on macOS/Linux replace `python` with `python3` if needed and keep the same arguments.

## 1. Preflight (10 seconds)

```powershell
$Skill = "<skill-dir>"          # folder containing SKILL.md
python "$Skill\scripts\render_html.py" --help
python -c "import playwright; print('playwright ok')"
ffmpeg -version | Select-Object -First 1
Get-Command chrome, msedge -ErrorAction SilentlyContinue
```

- **Recommended stack:** Python + Playwright (Python package) driving installed Chrome/Edge + ffmpeg. `render_html.py` works with Chrome/Edge channels without downloading Playwright browsers.
- **If `playwright` is missing:** do not install it without asking the user. Use the manual Chrome/Edge route (stills) or Pillow + ffmpeg route (stills and video), described below.
- **If ffmpeg is missing:** stills still work; for video, frames can be rendered with `--frames-dir`, then encoded elsewhere. Ask before installing system software.
- **Scratch paths:** use `$env:TEMP` on Windows for intermediate files, not a hard-coded `/tmp`.

---

## 2. HTML → still PNG/JPG (recommended for posters, thumbnails, illustrations, UI-like art)

Author one HTML file at the exact CSS canvas size, then render at 2× device scale.

```powershell
python "$Skill\scripts\render_html.py" `
  --html .\poster.html --out .\poster.png `
  --width 1080 --height 1350 --scale 2
# -> poster.png at 2160x2700
```

Useful flags:

| Flag | Use |
|---|---|
| `--time 1.2` | Still export of an animated page at 1.2 s (key frame / thumbnail) |
| `--transparent` | Transparent PNG (draw no background in the page) |
| `--browser chrome\|msedge\|chromium` | Force a browser; default tries Chrome → Edge → bundled Chromium |
| `--quality 92` | JPEG quality for `.jpg` / `.jpeg` output |

**Authoring checklist for the HTML**

- `html, body { margin: 0; width: Wpx; height: Hpx; overflow: hidden; }` and set a background color explicitly.
- Put everything inside a fixed `#stage` of `W×H` px; use absolute positioning or CSS grid. Do not rely on scroll height or viewport units that might differ.
- Use installed fonts only. Example stacks: `"Segoe UI", Arial, sans-serif`; `Georgia, "Times New Roman", serif`; `"Cambria", Georgia, serif`; `"Consolas", monospace`.
- Inline SVG for icons, logos, charts, masks and patterns; `data:` URIs for small textures (noise). Local images work via relative `src`.
- If the page needs async setup, set `window.__ready = (async () => { ... })()`; the renderer awaits it, then `document.fonts.ready`, image loads, and two animation frames.
- The renderer hides scrollbars and screenshots the viewport only (`full_page=False`).

**Manual Chrome/Edge fallback (no Playwright, verified giving 2× size)**

```powershell
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
# Edge alternative: "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$html = (Resolve-Path ".\poster.html").Path
$uri  = ([System.Uri]::new($html)).AbsoluteUri
$out  = Join-Path $PWD "poster.png"
& $chrome --headless=new --disable-gpu --hide-scrollbars `
  --window-size=1080,1350 --force-device-scale-factor=2 `
  "--screenshot=$out" $uri
```

This captures once after load; it does not wait for custom async setup, so for complex pages prefer the script. For animated pages, add a URL hash or query parameter (e.g. `poster.html?t=1.2`) and read it in your JS to set the time before capture.

---

## 3. HTML → MP4 (recommended for motion graphics, kinetic type, explainers)

### 3.1 Page contract

- Author at the final video dimensions (`--width × --height` CSS px, e.g. 1920×1080 or 1080×1920).
- Expose **`window.__seek(ms)`** that renders the complete frame for time `ms` from scratch. Every animated property must be assigned inside it. No timers, no `requestAnimationFrame` loops, no `Date.now()`, no unseeded `Math.random()`.
- Optional `window.__ready` (Promise) resolves when fonts, images or WebGL scenes are ready.
- CSS/Web Animations also work without `__seek`: the renderer pauses all animations and sets `currentTime = ms` each frame. If both exist, both are driven. JS-driven Canvas/WebGL needs `__seek`.
- Set `window.__seek(0)` at the end of the script so the first paint already matches frame 0.

### 3.2 Render

```powershell
python "$Skill\scripts\render_html.py" `
  --html .\teaser.html --out .\teaser.mp4 `
  --width 1080 --height 1920 --fps 30 --duration 6 `
  --crf 17 --preset medium `
  --contact-sheet .\teaser-contact.jpg
```

| Flag | Notes |
|---|---|
| `--duration` / `--fps` | Frames = `round(duration × fps)`. Default 30 fps; use 60 for fast motion. |
| `--crf` | 16–18 typical; 14–16 for dark, smooth gradients to reduce banding. |
| `--preset` | `medium` for drafts, `slow` for final if time allows. |
| `--contact-sheet` | 6-frame overview (`.jpg`/`.png`) for visual QA; adjust `--sheet-frames`. |
| `--frame-format jpg` (default) | Fast intermediate frames (quality `--frame-quality 95`). Use `--frame-format png` only when pixel-perfect intermediates matter. |
| `--frames-dir DIR` | Keep frames; skip temp deletion. |
| `--audio file.wav` | Mux audio, pad with silence to video length, AAC 192k. |

Rendering speed on a typical machine: JPEG intermediates ≈ 0.1 s/frame at 1080×1920 (180 frames ≈ 25 s including encode); PNG intermediates are ~7× slower. Draft at 720p or 30 fps first, then render the final.

### 3.3 Minimal HTML video template

```html
<!doctype html>
<html><head><meta charset="utf-8"><style>
  html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#0b0e14;color:#f4f1ea;
    font-family:"Segoe UI",Arial,sans-serif}
  #stage{position:relative;width:1080px;height:1920px;overflow:hidden;transform-origin:center;
    background:radial-gradient(800px 800px at 50% 40%,rgba(214,255,63,.18),transparent 60%),#0b0e14}
  #hero{position:absolute;inset:0;display:grid;place-items:center;text-align:center;
    font-weight:800;font-size:150px;line-height:.95;letter-spacing:-.04em}
</style></head><body>
<div id="stage"><div id="hero">Slow roast.<br><em>Loud</em> character.</div></div>
<script>
  const DURATION = 6;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const easeOutExpo = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
  const $ = (s) => document.querySelector(s);

  window.__seek = (ms) => {
    const t = ms / 1000;
    const p = easeOutExpo(seg(t, 0, 0.9));                    // enter 0–0.9 s
    // Frame 0 stays readable (65% opacity) and settles upward; the stage pushes in slowly.
    $('#hero').style.opacity = 0.65 + 0.35 * p;
    $('#hero').style.transform = `translateY(${(1 - p) * 40}px) scale(${0.97 + 0.03 * p})`;
    $('#stage').style.transform = `scale(${1 + 0.05 * (t / DURATION)})`;
  };
  window.__seek(0);
</script></body></html>
```

For multi-beat pieces, keep a beat table at the top of the script (`const BEATS = { heroIn: 0.3, copyIn: 1.4, ctaIn: 2.8, hold: 4.6 }`) and reference it from `__seek` so timing edits are one-line changes.

---

## 4. Pillow / pure-Python route (fallback, and great for procedural raster art)

Use Pillow when Playwright is unavailable, or when the image is naturally algorithmic (patterns, noise fields, pixel art, data-driven charts without a browser).

```python
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, S = 1080, 1350, 2                 # supersample 2x, downsample at the end
img = Image.new("RGB", (W * S, H * S), "#0b0e14")
d = ImageDraw.Draw(img, "RGBA")
d.ellipse((640*S, 80*S, 1260*S, 700*S), fill=(214, 255, 63))            # hero shape
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 150 * S)      # Segoe UI Bold
d.text((80*S, 880*S), "Slow roast.", font=font, fill="#f4f1ea")
img = img.resize((W, H), Image.Resampling.LANCZOS)
img.save("poster.png", optimize=True)
```

- **Supersample 2×** then downsample with LANCZOS for anti-aliased edges. (Pillow shapes are not anti-aliased at 1×.)
- **Fonts:** `C:/Windows/Fonts/segoeui.ttf` (regular), `segoeuib.ttf` (bold), `seguisb.ttf` (semibold), `georgia.ttf`, `georgiai.ttf`, `impact.ttf`, `consola.ttf`. Check names with `Get-ChildItem C:\Windows\Fonts`.
- **Gradients:** draw per-row/per-column lines, or build a small gradient with `Image.linear_gradient`/`radial_gradient`, resize, and tint. Add noise with `Image.effect_noise((W, H), 18)` blended at low opacity to prevent banding.
- **Alpha compositing:** draw overlays on RGBA layers with alpha, then `Image.alpha_composite`. Use `ImageFilter.GaussianBlur` for glows/shadows.
- **Text measurement:** `d.textbbox((0, 0), text, font=font)` to center/align and to assert the text fits inside its box.

**Pillow frame loop → MP4 (no browser):**

```python
# render.py — write frames to .\frames\frame_00000.png
from pathlib import Path
from PIL import Image, ImageDraw
W, H, FPS, DUR = 1080, 1920, 30, 6
out = Path("frames"); out.mkdir(exist_ok=True)
for i in range(round(FPS * DUR)):
    t = i / FPS
    img = Image.new("RGB", (W, H), "#0b0e14")
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((300, 500 + 60 * t, 780, 980 + 60 * t), fill=(214, 255, 63))
    img.save(out / f"frame_{i:05d}.png")
```

```powershell
ffmpeg -y -framerate 30 -start_number 0 -i .\frames\frame_%05d.png `
  -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -movflags +faststart `
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 out.mp4
```

Name frames with five or six zero-padded digits and no gaps. Clean the frames folder before re-rendering with a different duration, or old frames leak into the encode.

---

## 5. SVG, Canvas and WebGL notes

- **SVG** is excellent for logos, diagrams, icons, line art, charts and scalable illustrations. Inline it in HTML for full layout control (CSS fonts, flex/grid, text wrapping) and render via the HTML route. Standalone `.svg` can be opened by the same script: `--html icon.svg --out icon.png --width 512 --height 512 --scale 2` (set the SVG's intrinsic `width`/`height` and `viewBox`). SVG filters (`feTurbulence`, `feGaussianBlur`, `feDropShadow`), masks and gradients all render in Chrome.
- **Canvas 2D** suits particles, noise fields, generative patterns and chart-like drawings. Drive it from `__seek(ms)`; use seeded RNG; clear and redraw the whole canvas each call. Set canvas `width`/`height` attributes to the CSS pixel size (or 2× and scale the context for extra crispness on stills).
- **WebGL / Three.js:** only when the piece genuinely needs 3D or shader effects. Use a locally installed or vendored copy (avoid relying on a CDN), await initialization with `window.__ready`, update uniforms from `__seek(ms)`, then `renderer.render(scene, camera)`. Keep materials simple, use `antialias: true`, and test one frame before rendering the full clip.
- **Manim** (if already installed): strong for math/technical animations. `manim -qh scene.py SceneName`; output MP4 goes to `media/videos/...`. Do not install it for a one-off without asking.
- **Remotion** (if already installed in a Node project): `npx remotion render src/index.ts Composition out/video.mp4`; components are a function of `useCurrentFrame()`. Do not scaffold a Remotion project or install packages unless the user approves.

---

## 6. Audio: synthesize, normalize, mux

Simple ambient bed with ffmpeg (tested pattern; keep volume low):

```powershell
ffmpeg -y -f lavfi -i "sine=frequency=220:duration=6" `
  -af "tremolo=f=0.4:d=0.35,lowpass=f=900,volume=0.22,afade=t=in:d=0.4,afade=t=out:st=5.2:d=0.8" `
  -ar 48000 -ac 2 bed.wav
```

Short low thump for an impact accent:

```powershell
ffmpeg -y -f lavfi -i "sine=frequency=70:duration=0.35" `
  -af "afade=t=out:st=0.02:d=0.33,volume=0.9" -ar 48000 -ac 2 thump.wav
```

Normalize loudness before muxing (target −15 LUFS, peak ≤ −1.5 dBTP is a safe web range):

```powershell
ffmpeg -y -i mix.wav -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 final.wav
```

Then pass `--audio final.wav` to `render_html.py`. Audio shorter than the video is padded with silence and cut at video end; no audio flag = silent video (`-an`).

---

## 7. Other outputs and encoding recipes

**GIF** from an MP4 (15 fps, 640 px wide, two-pass palette for quality):

```powershell
ffmpeg -y -i teaser.mp4 -vf "fps=15,scale=640:-1:flags=lanczos,palettegen" palette.png
ffmpeg -y -i teaser.mp4 -i palette.png -lavfi "fps=15,scale=640:-1:flags=lanczos[x];[x][1:v]paletteuse" teaser.gif
```

**WebM (VP9, optional alpha):**

```powershell
ffmpeg -y -i frames\frame_%05d.png -c:v libvpx-vp9 -b:v 0 -crf 32 -pix_fmt yuva420p teaser.webm
```

**Contact sheet from existing frames** without re-rendering: run `render_html.py` with `--frames-dir` on the final render, or use ffmpeg:

```powershell
ffmpeg -y -i teaser.mp4 -vf "select='not(mod(n,30))',scale=480:-1,tile=3x2" -frames:v 1 sheet.jpg
```

**Still from an existing MP4** (prefer re-rendering with `--time` for lossless quality):

```powershell
ffmpeg -y -ss 2.0 -i teaser.mp4 -frames:v 1 poster.png
```

---

## 8. Verification commands

```powershell
# Video: codec, size, fps, frame count, duration, audio stream
ffprobe -v error -show_entries "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames:format=duration,size" -of default=nw=1 teaser.mp4

# Image: actual pixel dimensions + file size
python -c "from PIL import Image; im=Image.open('poster.png'); print(im.size, im.mode)"
Get-Item .\poster.png, .\teaser.mp4 | Select-Object Name, Length
```

Sanity expectations: still = `view_width × scale` by `view_height × scale`; video = even width/height, `nb_frames ≈ fps × duration`, `duration ≈ --duration`, video codec `h264`, audio `aac` only if `--audio` was passed.

---

## 9. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Python package 'playwright' is not available` | Playwright not installed | Use manual Chrome/Edge still route, or Pillow route; or ask the user before `python -m pip install playwright` |
| `Could not launch a browser` | No Chrome/Edge/Chromium found | Install Chrome/Edge (with approval) or run `python -m playwright install chromium` after approval |
| Screenshot is blank or old state | Assets/fonts not ready, or animation driven by timers | Use `window.__ready`, wait for fonts/images (script already does), move all animation into `__seek(ms)` |
| Video frames identical / missing animation | Page has no `__seek` and no CSS/Web Animations | Expose `window.__seek(ms)` or convert to CSS `@keyframes` |
| Text renders in a fallback font | Font family not installed / typo | Check `document.fonts.check('700 100px "Segoe UI"')`; list fonts with `Get-ChildItem C:\Windows\Fonts`; use a local file via `@font-face` |
| `H.264/yuv420p needs even dimensions` | Odd width or height | Use 1080×1920, 1920×1080, 1080×1080, etc. |
| Render is slow | PNG intermediates or huge canvas | Keep default `--frame-format jpg`; draft at 720p/30 fps; render final once |
| ffmpeg error about missing sequence | Stale frames with old extension/length | Render into a fresh `--frames-dir`; the script clears `frame_*.png`/`frame_*.jpg` in the chosen dir |
| MP4 won't play in some apps | Pixel format/tag issue | Keep `-pix_fmt yuv420p -movflags +faststart`; re-encode as in Section 3.2 |
| External image/font fails offline | Remote URL dependency | Download with permission to a local file or inline as data URI/SVG; never block delivery on a remote asset |

---

## 10. v2 renderer features (quick reference)

### Quality modes

```powershell
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 --mode cinematic
```

`fast` / `balanced` / `professional` / `cinematic` set scale, CRF, preset, frame quality,
supersample and motion blur. Explicit flags override the mode. Details: `references/quality-modes.md`.

### Parallel rendering and caching

```powershell
# 4 workers (measured 3.49x on a 12-core machine for 240 frames)
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 --workers 4

# reuse frames across runs (keyed by scene content + params + asset mtimes)
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 --cache-dir .cache\teaser
```

`--workers auto` (default) picks up to 4 workers, scaled to the frame count. `--no-cache-reuse`
forces a full re-render while still writing to the cache.

### Supersampling and motion blur

```powershell
# still: render 2x larger, Lanczos downsample (smoother type and edges)
python "$Skill\scripts\render_html.py" --html poster.html --out poster.png `
  --width 1080 --height 1350 --supersample 2

# video: 180-degree shutter motion blur (4 sub-frames per frame)
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 --motion-blur 4
```

Cost: supersample 2 = 4x pixels; motion blur 4 = 4x frames. Draft without them, render the final
with them.

### Key frames and metadata

```powershell
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 `
  --key-frames keys --key-times "0,1.5,3,5.9" `
  --metadata teaser.json
```

`--key-frames` writes full-resolution PNG stills for visual inspection. `--metadata` writes a JSON
report (version, scene hash, params, timings, probe, page info, errors). `--json` prints it to
stdout instead of the human summary.

### WebM and GIF

```powershell
# WebM (VP9); add --transparent for alpha
python "$Skill\scripts\render_html.py" --html logo.html --out logo.webm `
  --width 1080 --height 1080 --duration 4 --transparent

# GIF (15 fps, 640 px wide, two-pass palette)
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.gif `
  --width 1080 --height 1920 --duration 6
```

### Audio mixing

```powershell
python "$Skill\scripts\render_html.py" --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 `
  --audio bed.wav --audio thump.wav --audio-delay 0.8 `
  --audio-fade-in 0.2 --audio-fade-out 0.6 --loudnorm
```

Repeat `--audio` to mix tracks (`amix`). Audio is padded with silence and cut at the video end;
fades default to 0.1 s in / 0.6 s out.

### Automated QA

```powershell
python "$Skill\scripts\qa_check.py" --html teaser.html --width 1080 --height 1920 `
  --duration 6 --out teaser.mp4
```

Exit 0 = no blocking issue, 1 = P0 found. `--json` for machine output, `--strict` to fail on P1,
`--no-contrast` to skip the contrast pass. See `references/qa-checklist.md` §7.

### Security defaults

External requests are blocked and reported; only the scene folder, `/__skill__/...` (the skill's
`assets/`) and `--asset-root` directories are served. `--allow-net` opts out. Full model:
`references/security.md`.

### Error codes

`E_BAD_ARGS` (exit 2), `E_NO_PLAYWRIGHT`, `E_NO_BROWSER`, `E_NO_FFMPEG`, `E_FFMPEG_FAIL`,
`E_NO_SEEK`, `E_PAGE_ERROR`, `E_NO_PILLOW`. Each prints a `HINT:` line with the fix.
