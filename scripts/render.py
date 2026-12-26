#!/usr/bin/env python3
"""code2vid renderer: turn a code-written HTML scene into an image or a video.

Scene contract (see assets/scene.html):
  window.SCENE = {width, height, fps, duration}   # duration in seconds, 0 for a still
  window.renderFrame(t)                           # draw the state at time t (may be async)
CSS animations and Web Animations are also seeked to t automatically.

Examples:
  render.py scene.html --check
  render.py scene.html --sheet 12 -o sheet.png
  render.py scene.html --still 2.5 -o frame.png
  render.py scene.html -o out.mp4 --motion-blur 4 --audio music.mp3
"""
import argparse
import io
import math
import mimetypes
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlparse

try:
    from PIL import Image, ImageChops, ImageDraw, ImageStat
    from playwright.sync_api import sync_playwright
except ImportError as e:
    sys.exit(f"Missing dependency: {e.name}. Run: pip install pillow playwright "
             "&& playwright install chromium")

ORIGIN = "http://scene.local/"

SEEK_JS = """async (t) => {
  for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
  for (const s of document.querySelectorAll('svg')) {
    if (s.pauseAnimations) { s.pauseAnimations(); s.setCurrentTime(t); }
  }
  if (window.renderFrame) await window.renderFrame(t);
}"""

LAYOUT_JS = """([w, h]) => {
  const out = [], boxes = [], minPx = Math.min(w, h) * 0.022;
  const label = el => '"' + el.textContent.trim().replace(/\\s+/g, ' ').slice(0, 30) + '"';
  const opacity = el => {
    let o = 1;
    for (; el && el.nodeType === 1; el = el.parentElement) {
      const s = getComputedStyle(el);
      if (s.display === 'none' || s.visibility === 'hidden') return 0;
      o *= parseFloat(s.opacity);
    }
    return o;
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('[data-check="ignore"],script,style')) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!own.length || opacity(el) < 0.5) continue;
    const range = document.createRange(), rects = [];
    for (const n of own) { range.selectNodeContents(n); rects.push(...range.getClientRects()); }
    for (const r of rects) {
      if (r.right > w + 1 || r.bottom > h + 1 || r.left < -1 || r.top < -1)
        out.push('text leaves the canvas: ' + label(el));
      boxes.push({el, r});
    }
    let size = parseFloat(getComputedStyle(el).fontSize);
    const m = el.getScreenCTM ? el.getScreenCTM() : null;
    if (m) size *= Math.hypot(m.a, m.b);
    if (size < minPx) out.push(`text smaller than ${Math.ceil(minPx)}px: ${label(el)}`);
    const s = getComputedStyle(el);
    if (s.overflow !== 'visible' &&
        (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2))
      out.push('text is clipped by its box: ' + label(el));
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el)) continue;
    const x = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
    const y = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (x <= 0 || y <= 0) continue;
    const small = Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
    if (x * y > small * 0.15) out.push(`text overlaps: ${label(a.el)} and ${label(b.el)}`);
  }
  return [...new Set(out)];
}"""


class Scene:
    def __init__(self, pw, args):
        self.root = args.scene.resolve().parent
        self.errors = []
        launch = {"args": ["--force-color-profile=srgb", "--font-render-hinting=none",
                           "--enable-unsafe-swiftshader"]}
        if args.browser:
            launch["executable_path"] = args.browser
        try:
            self.browser = pw.chromium.launch(**launch)
        except Exception as e:
            sys.exit(f"Could not start Chromium ({str(e).splitlines()[0]}).\n"
                     "Run: playwright install chromium  (or pass --browser /path/to/chrome)")

        # First load reads window.SCENE, second load applies the real size and density.
        probe = self._open(args, 1280, 720, 1)
        meta = probe.evaluate("() => window.SCENE || {}")
        probe.context.close()
        self.errors.clear()
        self.width = args.width or meta.get("width", 1920)
        self.height = args.height or meta.get("height", 1080)
        self.fps = args.fps or meta.get("fps", 30)
        self.duration = args.duration if args.duration is not None else meta.get("duration", 0)
        self.density = args.scale * args.supersample
        self.out_size = (round(self.width * args.scale), round(self.height * args.scale))
        self.transparent = args.transparent
        self.page = self._open(args, self.width, self.height, self.density)

    def _open(self, args, width, height, density):
        ctx = self.browser.new_context(viewport={"width": width, "height": height},
                                       device_scale_factor=density)
        page = ctx.new_page()

        def serve(route):
            url = route.request.url
            if not url.startswith(ORIGIN):
                if args.allow_net or url.startswith(("data:", "blob:")):
                    return route.continue_()
                self.errors.append(f"network blocked (save the file locally): {url}")
                return route.abort()
            path = (self.root / unquote(urlparse(url).path).lstrip("/")).resolve()
            if not path.is_relative_to(self.root) or not path.is_file():
                if not url.endswith("favicon.ico"):
                    self.errors.append(f"missing file: {path.name}")
                return route.fulfill(status=404, body="")
            ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            if path.suffix in (".js", ".mjs"):
                ctype = "text/javascript"
            route.fulfill(body=path.read_bytes(), content_type=ctype)

        page.route("**/*", serve)
        page.on("pageerror", lambda e: self.errors.append(f"script error: {e}"))
        page.on("console", lambda m: m.type == "error" and "Failed to load resource" not in m.text
                and self.errors.append(f"console: {m.text}"))
        page.goto(ORIGIN + args.scene.name, wait_until="load")
        page.evaluate("""async () => {
          if (window.sceneReady) await window.sceneReady;
          await document.fonts.ready;
          await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
        }""")
        return page

    def png(self, t):
        self.page.evaluate(SEEK_JS, t)
        return self.page.screenshot(type="png", omit_background=self.transparent)

    def image(self, t):
        img = Image.open(io.BytesIO(self.png(t))).convert("RGBA" if self.transparent else "RGB")
        if img.size != self.out_size:
            img = img.resize(self.out_size, Image.LANCZOS)
        return img


def sample_times(duration, n):
    if duration <= 0 or n <= 1:
        return [0.0]
    return [duration * (i + 0.5) / n for i in range(n)]


def check(scene):
    warnings = []
    times = sample_times(scene.duration, 8)
    if scene.duration > 0:
        times = [0.0] + times + [max(0, scene.duration - 1 / scene.fps)]
    frames = []
    for t in times:
        img = scene.image(t).convert("RGB")
        frames.append(img)
        if max(ImageStat.Stat(img).stddev) < 2:
            warnings.append(f"t={t:.2f}s: frame is blank or one flat color")
        for msg in scene.page.evaluate(LAYOUT_JS, [scene.width, scene.height]):
            warnings.append(f"t={t:.2f}s: {msg}")

    # Same time must give the same picture, whatever was drawn before it.
    mid = scene.duration / 2
    first = scene.image(mid).convert("RGB")
    scene.image(0)
    again = scene.image(mid).convert("RGB")
    # Blur and filters can shift anti-aliased pixels slightly, so only count clear changes.
    if ImageChops.difference(first, again).convert("L").getextrema()[1] > 32:
        scene.errors.append("not deterministic: the same time rendered twice differs. "
                            "Remove Math.random(), Date.now() and state carried between frames")
    if scene.duration > 0 and all(
            not ImageChops.difference(frames[0], f).getbbox() for f in frames[1:]):
        scene.errors.append("nothing moves: every sampled frame is identical")

    seen = set()
    for w in warnings:  # report each problem once, at the first time it appears
        key = w.split(": ", 1)[1]
        if key not in seen:
            seen.add(key)
            print("WARN ", w)
    return len(seen)


def contact_sheet(scene, n, out):
    times = sample_times(scene.duration, n)
    cols = min(len(times), 4 if scene.width >= scene.height else 6)
    tw = 1600 // cols
    th = round(tw * scene.height / scene.width)
    sheet = Image.new("RGB", (cols * tw, math.ceil(len(times) / cols) * (th + 24)), "#222")
    draw = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        x, y = i % cols * tw, i // cols * (th + 24)
        sheet.paste(scene.image(t).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        draw.text((x + 6, y + th + 5), f"t = {t:.2f}s", fill="white")
    sheet.save(out)


def video(scene, args, out):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not installed")
    if scene.duration <= 0:
        sys.exit("Video needs a duration: set window.SCENE.duration or pass --duration")
    blur, fps = max(1, args.motion_blur), scene.fps
    total = round(scene.duration * fps)
    w, h = (v - v % 2 for v in scene.out_size)  # video codecs need even sizes
    chain = []
    if blur > 1:
        chain += [f"tmix=frames={blur}", f"select='not(mod(n+1\\,{blur}))'",
                  f"setpts=N/({fps}*TB)"]
    chain.append(f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709:out_range=tv")

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png",
           "-framerate", str(fps * blur), "-i", "-"]
    ext = out.suffix.lower()
    if args.audio and ext != ".gif":
        cmd += ["-i", str(args.audio)]
    if ext == ".gif":
        cmd += ["-filter_complex", ",".join(chain[:-1] + [f"scale={w}:{h}:flags=lanczos"]) +
                ",split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a"]
    else:
        cmd += ["-vf", ",".join(chain + ["format=yuv420p"]), "-colorspace", "bt709",
                "-color_primaries", "bt709", "-color_trc", "bt709"]
        if ext == ".webm":
            cmd += ["-c:v", "libvpx-vp9", "-crf", str(args.crf + 12), "-b:v", "0"]
        else:
            cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf),
                    "-movflags", "+faststart"]
        if args.audio:
            fade = max(0, scene.duration - 1)
            cmd += ["-map", "0:v", "-map", "1:a", "-af", f"apad,afade=t=out:st={fade}:d=1",
                    "-c:a", "libopus" if ext == ".webm" else "aac", "-b:a", "192k"]
    cmd += ["-r", str(fps), "-t", str(total / fps), str(out)]

    with tempfile.TemporaryFile() as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(total):
                for k in range(blur):  # sub-frames cover half the frame: a 180 degree shutter
                    proc.stdin.write(scene.png((i + 0.5 * k / blur) / fps))
                if scene.errors:
                    proc.kill()
                    return
                if i % fps == 0:
                    print(f"frame {i}/{total}", file=sys.stderr, flush=True)
            proc.stdin.close()
        except BrokenPipeError:
            pass
        if proc.wait() != 0:
            log.seek(0)
            sys.exit("ffmpeg failed:\n" + log.read().decode(errors="replace")[-2000:])


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scene", type=Path, help="scene HTML file")
    p.add_argument("-o", "--out", type=Path, help=".png .jpg .webp .mp4 .webm or .gif")
    p.add_argument("--check", action="store_true", help="find errors and layout problems")
    p.add_argument("--sheet", type=int, metavar="N", help="contact sheet of N frames")
    p.add_argument("--still", type=float, metavar="T", help="one image at time T")
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--fps", type=int)
    p.add_argument("--duration", type=float)
    p.add_argument("--scale", type=float, default=1, help="output size multiplier")
    p.add_argument("--supersample", type=float, default=1,
                   help="render larger then downsample, for smoother edges")
    p.add_argument("--motion-blur", type=int, default=1, metavar="N",
                   help="sub-frames per video frame (4 is a good value)")
    p.add_argument("--crf", type=int, default=17, help="video quality, lower is better")
    p.add_argument("--audio", type=Path, help="audio file to add to the video")
    p.add_argument("--transparent", action="store_true", help="keep alpha (PNG/WebP)")
    p.add_argument("--allow-net", action="store_true", help="let the scene load web URLs")
    p.add_argument("--browser", help="path to a Chrome/Chromium executable")
    args = p.parse_args()

    if not args.scene.is_file():
        sys.exit(f"No such scene file: {args.scene}")
    if args.audio and not args.audio.is_file():
        sys.exit(f"No such audio file: {args.audio}")
    if not args.check and not args.out:
        p.error("give -o OUTPUT, or use --check")

    with sync_playwright() as pw:
        scene = Scene(pw, args)
        warnings = 0
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
        if args.check:
            warnings = check(scene)
        elif args.sheet:
            contact_sheet(scene, args.sheet, args.out)
        elif args.still is None and args.out.suffix.lower() in (".mp4", ".webm", ".gif"):
            video(scene, args, args.out)
        else:
            img = scene.image(args.still or 0)
            if args.out.suffix.lower() in (".jpg", ".jpeg"):
                img.convert("RGB").save(args.out, quality=95, subsampling=0)
            else:
                img.save(args.out)
        errors = list(dict.fromkeys(scene.errors))
        scene.browser.close()

    for e in errors:
        print("ERROR", e)
    if errors:
        sys.exit(1)
    if args.check:
        print(f"check finished: 0 errors, {warnings} warning(s)")
    else:
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
