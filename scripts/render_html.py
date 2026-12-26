#!/usr/bin/env python
"""code2vid renderer: deterministic HTML/CSS/JS/Canvas/WebGL -> PNG/JPG still or MP4/WebM/GIF video.

Scene contract (video):
  - The page is authored at exactly --width x --height CSS pixels.
  - Expose window.__seek(ms) that renders the frame for time `ms` (pure function of time).
  - Or rely on CSS/Web Animations / SVG SMIL; they are paused and seeked automatically.
  - Optional window.__ready (Promise) for async asset setup.

Security model (see references/security.md):
  - The scene is served from a virtual origin (http://code2vid.local/) by a request
    interceptor that only resolves files inside the scene folder, the skill's assets
    folder (/__skill__/components/..., /__skill__/styles/...) and any --asset-root.
    Everything else is aborted and reported.
  - Pass --allow-net to permit external requests (not recommended: breaks determinism).
  - This is a containment layer against accidental network/asset access, NOT a hardened
    sandbox: the page still runs with normal browser privileges inside headless Chrome.

Requires: Python 3.9+, playwright (python package), an installed Chrome/Edge or
Playwright Chromium, and ffmpeg on PATH for video. Pillow is optional and used for
--contact-sheet, --supersample and --key-frames post-processing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

VERSION = "2.0.0"

ORIGIN = "http://code2vid.local"
SKILL_PREFIX = "/__skill__/"
STILL_EXTS = {".png", ".jpg", ".jpeg"}
VIDEO_EXTS = {".mp4", ".webm", ".gif"}

# Deterministic, headless-safe Chromium flags. srgb + no hinting keep text metrics and
# colors identical across machines; swiftshader keeps WebGL working without a GPU.
LAUNCH_ARGS = [
    "--hide-scrollbars",
    "--force-color-profile=srgb",
    "--font-render-hinting=none",
    "--disable-lcd-text",
    "--enable-unsafe-swiftshader",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
]
GPU_ARGS = ["--use-gl=angle", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"]

MIME_OVERRIDES = {
    ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
    ".html": "text/html", ".htm": "text/html", ".svg": "image/svg+xml",
    ".json": "application/json", ".woff2": "font/woff2", ".woff": "font/woff",
    ".ttf": "font/ttf", ".otf": "font/otf", ".webp": "image/webp", ".avif": "image/avif",
    ".mp4": "video/mp4", ".webm": "video/webm", ".wav": "audio/wav", ".mp3": "audio/mpeg",
    ".ogg": "audio/ogg", ".m4a": "audio/mp4",
}

EXIT_USAGE = 2
EXIT_RENDER = 1


def die(code: str, message: str, hint: str | None = None, exit_code: int = EXIT_RENDER) -> None:
    """Print a structured error and exit. Codes are stable and documented in README.md."""
    print(f"[code2vid] ERROR {code}: {message}", file=sys.stderr)
    if hint:
        print(f"[code2vid] HINT: {hint}", file=sys.stderr)
    raise SystemExit(exit_code)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="render_html.py",
        description="Render an HTML page to a high-resolution still (PNG/JPG) or a deterministic video (MP4/WebM/GIF).",
        epilog="Examples:\n"
               "  render_html.py --html poster.html --out poster.png --width 1080 --height 1350\n"
               "  render_html.py --html teaser.html --out teaser.mp4 --width 1080 --height 1920 --fps 30 --duration 6\n"
               "  render_html.py --html teaser.html --out teaser.mp4 --width 1080 --height 1920 --duration 6 --mode cinematic\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--version", action="version", version=f"code2vid {VERSION}")
    p.add_argument("--html", required=True, help="Path to the HTML (or SVG) file to render.")
    p.add_argument("--out", required=True, help="Output path: .png/.jpg/.jpeg (still) or .mp4/.webm/.gif (video).")
    p.add_argument("--width", type=int, required=True, help="Viewport width in CSS pixels (even number for video).")
    p.add_argument("--height", type=int, required=True, help="Viewport height in CSS pixels (even number for video).")

    g = p.add_argument_group("quality")
    g.add_argument("--mode", choices=["fast", "balanced", "professional", "cinematic"], default=None,
                   help="Production mode preset (see references/quality-modes.md). Explicit flags override it.")
    g.add_argument("--scale", type=float, default=None,
                   help="Device scale factor for stills (default 2). Video renders at scale 1.")
    g.add_argument("--supersample", type=int, default=None,
                   help="Render N x larger, then downsample with Lanczos (default 1; 2 = smoother edges, ~4x pixels).")
    g.add_argument("--motion-blur", type=int, default=None,
                   help="Video only: sub-frames per frame for 180-degree shutter motion blur (default 1 = off; 4 is good).")
    g.add_argument("--crf", type=int, default=None, help="x264/VP9 quality, lower is better (default 17; range 14-20).")
    g.add_argument("--preset", default=None, help="x264 preset (default medium).")
    g.add_argument("--quality", type=int, default=92, help="JPEG still quality (default 92).")
    g.add_argument("--frame-format", choices=["jpg", "png"], default=None,
                   help="Video intermediate frame format (default jpg: ~7x faster capture; png for pixel-perfect frames).")
    g.add_argument("--frame-quality", type=int, default=None,
                   help="JPEG quality for intermediate video frames, 1-100 (default 95).")
    g.add_argument("--transparent", action="store_true",
                   help="Omit the page background (PNG stills, WebM video).")

    g = p.add_argument_group("timeline")
    g.add_argument("--time", type=float, default=None,
                   help="Still only: timeline time in seconds to seek to before capture (default 0).")
    g.add_argument("--fps", type=int, default=30, help="Video frame rate (default 30).")
    g.add_argument("--duration", type=float, default=None, help="Video duration in seconds (required for video).")

    g = p.add_argument_group("audio")
    g.add_argument("--audio", action="append", default=None,
                   help="Audio file to mux into the video. Repeat the flag to mix several tracks.")
    g.add_argument("--audio-fade-in", type=float, default=0.1, help="Audio fade-in seconds (default 0.1).")
    g.add_argument("--audio-fade-out", type=float, default=0.6, help="Audio fade-out seconds (default 0.6).")
    g.add_argument("--audio-delay", type=float, default=0.0, help="Delay audio start by N seconds (default 0).")
    g.add_argument("--audio-gain", type=float, default=0.0, help="Audio gain in dB applied before muxing (default 0).")
    g.add_argument("--loudnorm", action="store_true",
                   help="Normalize audio to about -15 LUFS / -1.5 dBTP before muxing.")

    g = p.add_argument_group("inspection")
    g.add_argument("--contact-sheet", default=None, help="Video only: write an N-frame contact sheet (.png/.jpg).")
    g.add_argument("--sheet-frames", type=int, default=6, help="Frames sampled for the contact sheet (default 6).")
    g.add_argument("--sheet-cols", type=int, default=3, help="Contact sheet columns (default 3).")
    g.add_argument("--sheet-width", type=int, default=520, help="Contact sheet thumbnail width in px (default 520).")
    g.add_argument("--key-frames", default=None,
                   help="Video only: directory to write full-resolution PNG key frames into.")
    g.add_argument("--key-times", default=None,
                   help="Comma-separated times (seconds) for --key-frames (default: 0, middle, last frame).")
    g.add_argument("--frames-dir", default=None, help="Video only: keep intermediate frames in this directory.")
    g.add_argument("--metadata", default=None, help="Write a JSON render-metadata file to this path.")
    g.add_argument("--json", action="store_true", help="Print the render metadata as JSON on stdout.")

    g = p.add_argument_group("performance")
    g.add_argument("--workers", default=None,
                   help="Parallel render workers: an integer or 'auto' (default auto: up to 4, scaled to frame count).")
    g.add_argument("--cache-dir", default=None,
                   help="Reuse rendered frames across runs (keyed by scene content + params + asset mtimes).")
    g.add_argument("--no-cache-reuse", action="store_true", help="Write to the cache but re-render every frame.")
    g.add_argument("--gpu", action="store_true",
                   help="Try hardware GPU rasterization (opt-in; output may differ slightly from the software path).")

    g = p.add_argument_group("security and limits")
    g.add_argument("--allow-net", action="store_true",
                   help="Allow external network requests from the scene (default: blocked and reported).")
    g.add_argument("--asset-root", action="append", default=None,
                   help="Extra directory the scene may load files from (repeatable).")
    g.add_argument("--timeout", type=float, default=30.0, help="Page load timeout in seconds (default 30).")
    g.add_argument("--frame-timeout", type=float, default=60.0, help="Per-frame capture timeout in seconds (default 60).")
    g.add_argument("--max-pixels", type=int, default=40_000_000,
                   help="Refuse renders above this many output pixels (default 40 MP).")
    g.add_argument("--max-frames", type=int, default=7200,
                   help="Refuse videos above this many frames (default 7200 = 4 min at 30 fps).")
    g.add_argument("--strict", action="store_true",
                   help="Treat captured page errors (JS exceptions, blocked requests, missing files) as fatal.")

    g = p.add_argument_group("environment")
    g.add_argument("--browser", choices=["auto", "chrome", "msedge", "chromium"], default="auto",
                   help="Browser to use (default auto: Chrome, then Edge, then Playwright Chromium).")
    g.add_argument("--browser-path", default=None, help="Explicit path to a Chrome/Chromium executable.")
    g.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path (default: ffmpeg on PATH).")
    g.add_argument("--ffprobe", default=None, help="ffprobe executable or path (default: next to ffmpeg / on PATH).")
    g.add_argument("--gif-fps", type=int, default=15, help="GIF output frame rate (default 15).")
    g.add_argument("--gif-width", type=int, default=640, help="GIF output width in px (default 640).")
    g.add_argument("--quiet", action="store_true", help="Suppress progress output.")
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Quality modes
# ---------------------------------------------------------------------------

BASE_DEFAULTS = {
    "scale": 2.0, "crf": 17, "preset": "medium", "frame_quality": 95,
    "supersample": 1, "motion_blur": 1, "frame_format": "jpg", "workers": "auto",
}

# Modes change the *production* defaults, not just resolution. See references/quality-modes.md.
MODE_DEFAULTS = {
    "fast":         {"scale": 1.5, "crf": 20, "preset": "veryfast", "frame_quality": 90,
                     "supersample": 1, "motion_blur": 1, "frame_format": "jpg", "workers": "auto"},
    "balanced":     {"scale": 2.0, "crf": 17, "preset": "medium", "frame_quality": 95,
                     "supersample": 1, "motion_blur": 1, "frame_format": "jpg", "workers": "auto"},
    "professional": {"scale": 2.0, "crf": 15, "preset": "slow", "frame_quality": 97,
                     "supersample": 2, "motion_blur": 1, "frame_format": "jpg", "workers": "auto"},
    "cinematic":    {"scale": 2.0, "crf": 14, "preset": "slow", "frame_quality": 97,
                     "supersample": 2, "motion_blur": 4, "frame_format": "jpg", "workers": "auto"},
}


def resolve_defaults(args: argparse.Namespace) -> None:
    """Fill unset quality flags from BASE_DEFAULTS overlaid with the chosen --mode."""
    resolved = dict(BASE_DEFAULTS)
    if args.mode:
        resolved.update(MODE_DEFAULTS[args.mode])
    for key, value in resolved.items():
        if getattr(args, key) is None:
            setattr(args, key, value)


# ---------------------------------------------------------------------------
# Browser + virtual origin
# ---------------------------------------------------------------------------

WAIT_JS = r"""
async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const out = { hasSeek: false, animations: 0, smil: 0, readyError: null, imagesFailed: [] };
  try {
    if (window.__ready && typeof window.__ready.then === 'function') {
      await Promise.race([window.__ready, sleep(15000)]);
    }
  } catch (e) { out.readyError = String((e && e.message) || e); }
  try { await Promise.race([document.fonts.ready, sleep(8000)]); } catch (e) {}
  const imgs = Array.from(document.images || []);
  await Promise.race([
    Promise.all(imgs.map((img) => img.complete ? Promise.resolve() :
      new Promise((res) => {
        img.addEventListener('load', res, { once: true });
        img.addEventListener('error', res, { once: true });
      }))),
    sleep(10000)
  ]);
  for (const img of imgs) {
    if (!img.complete || img.naturalWidth === 0) out.imagesFailed.push(img.currentSrc || img.src);
  }
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  out.hasSeek = typeof window.__seek === 'function';
  out.animations = document.getAnimations ? document.getAnimations().length : 0;
  out.smil = document.querySelectorAll('svg animate, svg animateTransform, svg animateMotion').length;
  return out;
}
"""

# One round trip per frame: pause/seek CSS + Web Animations, seek SVG SMIL, call __seek,
# then wait two animation frames so the paint is committed before the screenshot.
SEEK_JS = r"""
async (ms) => {
  const anims = document.getAnimations ? document.getAnimations() : [];
  for (const a of anims) { try { a.pause(); a.currentTime = ms; } catch (e) {} }
  for (const s of document.querySelectorAll('svg')) {
    if (s.pauseAnimations) { try { s.pauseAnimations(); s.setCurrentTime(ms / 1000); } catch (e) {} }
  }
  if (typeof window.__seek === 'function') window.__seek(ms);
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  return anims.length;
}
"""


def import_playwright():
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
        return sync_playwright
    except Exception as exc:  # pragma: no cover - depends on environment
        die(
            "E_NO_PLAYWRIGHT",
            f"Python package 'playwright' is not available ({exc}).",
            hint="Ask the user before running 'python -m pip install playwright'. Meanwhile use the "
                 "manual Chrome/Edge still route or the Pillow route in references/render-recipes.md.",
        )


def launch_browser(p, choice: str, browser_path: str | None = None, gpu: bool = False):
    """Try the requested browser and return (browser, label)."""
    args = list(LAUNCH_ARGS) + (GPU_ARGS if gpu else [])
    attempts = []
    if browser_path:
        attempts.append(("explicit path", {"executable_path": browser_path}))
    else:
        if choice in ("auto", "chrome"):
            attempts.append(("chrome channel", {"channel": "chrome"}))
        if choice in ("auto", "msedge"):
            attempts.append(("msedge channel", {"channel": "msedge"}))
        if choice in ("auto", "chromium"):
            attempts.append(("bundled chromium", {}))
    errors = []
    for label, kwargs in attempts:
        try:
            return p.chromium.launch(headless=True, args=args, **kwargs), label
        except Exception as exc:
            errors.append(f"{label}: {str(exc).splitlines()[0]}")
    die(
        "E_NO_BROWSER",
        "Could not launch a browser. Tried: " + " | ".join(errors),
        hint="Install Chrome/Edge, pass --browser-path, or run 'python -m playwright install chromium' "
             "after asking the user.",
    )


def guess_mime(path: Path) -> str:
    override = MIME_OVERRIDES.get(path.suffix.lower())
    if override:
        return override
    return mimetypes.guess_type(path.name)[0] or "application/octet-stream"


class SceneServer:
    """Serves the scene folder (and the skill folder) from a virtual origin.

    Anything outside those roots is aborted and recorded, so a scene cannot silently
    depend on the network or read arbitrary files.
    """

    def __init__(self, scene_path: Path, skill_root: Path, asset_roots: list[Path],
                 allow_net: bool, errors: list, lock: threading.Lock | None = None):
        self.scene_root = scene_path.parent.resolve()
        self.scene_name = scene_path.name
        self.skill_root = skill_root.resolve()
        self.asset_roots = [r.resolve() for r in asset_roots]
        self.allow_net = allow_net
        self.errors = errors
        self.lock = lock

    @property
    def url(self) -> str:
        return f"{ORIGIN}/{quote(self.scene_name)}"

    def record(self, kind: str, message: str) -> None:
        if self.lock:
            with self.lock:
                self.errors.append((kind, message))
        else:
            self.errors.append((kind, message))

    def _resolve(self, url_path: str) -> Path | None:
        if url_path.startswith(SKILL_PREFIX):
            # /__skill__/components/x.js -> <skill>/assets/components/x.js
            rel = url_path[len(SKILL_PREFIX):]
            base = self.skill_root / "assets"
            cand = (base / rel).resolve()
            return cand if cand.is_relative_to(base) else None
        rel = url_path.lstrip("/")
        for root in [self.scene_root, *self.asset_roots]:
            cand = (root / rel).resolve()
            if cand.is_relative_to(root) and cand.is_file():
                return cand
        cand = (self.scene_root / rel).resolve()
        return cand if cand.is_relative_to(self.scene_root) else None

    def handle(self, route) -> None:
        url = route.request.url
        if url.startswith(("data:", "blob:")):
            return route.continue_()
        if not url.startswith(ORIGIN):
            if self.allow_net:
                return route.continue_()
            self.record("network", f"blocked external request: {url}")
            return route.abort()
        url_path = unquote(urlparse(url).path)
        target = self._resolve(url_path)
        if target is None or not target.is_file():
            if not url_path.endswith("favicon.ico"):
                self.record("missing", f"missing file: {url_path}")
            return route.fulfill(status=404, body="")
        try:
            body = target.read_bytes()
        except OSError as exc:
            self.record("missing", f"unreadable file: {url_path} ({exc})")
            return route.fulfill(status=404, body="")
        return route.fulfill(body=body, content_type=guess_mime(target))


def open_scene(browser, server: SceneServer, width: int, height: int, density: float,
               timeout: float, errors: list, lock: threading.Lock | None = None):
    """Open the scene in a fresh context and wait for assets. Returns (context, page, info)."""
    context = browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=density,
    )
    page = context.new_page()
    page.set_default_timeout(timeout * 1000)
    page.route("**/*", server.handle)

    def record(kind: str, message: str) -> None:
        if lock:
            with lock:
                errors.append((kind, message))
        else:
            errors.append((kind, message))

    def on_console(msg) -> None:
        if msg.type == "error" and "Failed to load resource" not in msg.text:
            record("console", f"console.error: {msg.text}")

    page.on("pageerror", lambda e: record("pageerror", f"script error: {e}"))
    page.on("console", on_console)
    page.goto(server.url, wait_until="load", timeout=int(timeout * 1000))
    info = page.evaluate(WAIT_JS)
    if info.get("readyError"):
        record("ready", f"window.__ready rejected: {info['readyError']}")
    for src in info.get("imagesFailed", []):
        record("missing", f"image failed to load: {src}")
    return context, page, info


def seek(page, ms: float) -> None:
    """Render the frame for `ms`. A throwing __seek is a structured error, not a traceback."""
    try:
        page.evaluate(SEEK_JS, ms)
    except Exception as exc:
        first = str(exc).strip().splitlines()[0] if str(exc).strip() else repr(exc)
        die("E_PAGE_ERROR", f"window.__seek({ms:.0f}) threw: {first}",
            hint="Fix the exception in __seek; a thrown error leaves the frame partially drawn.")


# ---------------------------------------------------------------------------
# Inspection helpers
# ---------------------------------------------------------------------------

def _sheet_font(size: int = 17):
    from PIL import ImageFont  # type: ignore
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf",
                 "Helvetica.ttc", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    for path in ("C:/Windows/Fonts/segoeui.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                 "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def make_contact_sheet(frame_paths: list[Path], sample_indices: list[int], fps: float,
                       out_path: Path, cols: int = 3, thumb_w: int = 520, blur: int = 1) -> bool:
    """Tile sampled output frames into one labelled image for visual QA."""
    try:
        from PIL import Image, ImageDraw  # type: ignore
    except Exception:
        print("[code2vid] WARN: Pillow not installed; skipping contact sheet.", file=sys.stderr)
        return False

    thumbs = []
    for idx in sample_indices:
        src = frame_paths[min(idx * blur, len(frame_paths) - 1)]
        if not src.is_file():
            continue
        with Image.open(src) as im:
            base = im.convert("RGB")
            w, h = base.size
            tw = max(64, thumb_w)
            th = max(1, round(h * tw / w))
            thumbs.append((idx, base.resize((tw, th), Image.Resampling.LANCZOS)))
    if not thumbs:
        return False

    cols = max(1, min(cols, len(thumbs)))
    rows = (len(thumbs) + cols - 1) // cols
    tw, th = thumbs[0][1].size
    pad, label_h = 14, 30
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad,
                              rows * (th + label_h) + (rows + 1) * pad), (16, 18, 22))
    draw = ImageDraw.Draw(sheet)
    font = _sheet_font(17)
    for n, (idx, im) in enumerate(thumbs):
        r, c = divmod(n, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + label_h + pad)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + th + 6), f"frame {idx}  |  t = {idx / fps:.2f}s",
                  fill=(228, 230, 235), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        sheet.save(out_path, quality=88, optimize=True)
    else:
        sheet.save(out_path, optimize=True)
    return True


def resolve_tool(name: str, explicit: str | None = None) -> str | None:
    """Resolve an executable from an explicit path, PATH, or next to a sibling tool."""
    if explicit:
        p = Path(explicit).expanduser()
        if p.is_file():
            return str(p)
        found = shutil.which(explicit)
        if found:
            return found
    return shutil.which(name)


def probe_media(path: Path, ffprobe: str | None = None, ffmpeg: str = "ffmpeg") -> dict | None:
    """Return structured facts about a rendered file (codec, size, fps, frames, duration)."""
    exe = resolve_tool("ffprobe", ffprobe)
    if not exe:
        ff = resolve_tool("ffmpeg", ffmpeg)
        if ff:
            sibling = Path(ff).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe")
            if sibling.is_file():
                exe = str(sibling)
    if not exe:
        return None
    cmd = [exe, "-v", "error", "-show_entries",
           "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,"
           "r_frame_rate,nb_frames,pix_fmt,sample_rate,channels",
           "-of", "json", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        return None
    try:
        data = json.loads(proc.stdout)
    except Exception:
        return None
    out: dict = {"video": None, "audio": None}
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and out["video"] is None:
            out["video"] = {
                "codec": s.get("codec_name"), "width": s.get("width"), "height": s.get("height"),
                "fps": s.get("r_frame_rate"), "frames": s.get("nb_frames"), "pix_fmt": s.get("pix_fmt"),
            }
        elif s.get("codec_type") == "audio" and out["audio"] is None:
            out["audio"] = {
                "codec": s.get("codec_name"), "sample_rate": s.get("sample_rate"),
                "channels": s.get("channels"),
            }
    fmt = data.get("format", {})
    if fmt.get("duration") is not None:
        out["duration"] = round(float(fmt["duration"]), 3)
    if fmt.get("size") is not None:
        out["bytes"] = int(fmt["size"])
    if fmt.get("bit_rate") is not None:
        out["bitrate_kbps"] = round(int(fmt["bit_rate"]) / 1000)
    return out


def describe_probe(probe: dict | None) -> str:
    if not probe:
        return "unknown"
    parts = []
    v = probe.get("video")
    if v:
        parts.append(f"video={v.get('codec')} {v.get('width')}x{v.get('height')} @ {v.get('fps')} "
                     f"frames={v.get('frames')} pix_fmt={v.get('pix_fmt')}")
    a = probe.get("audio")
    if a:
        parts.append(f"audio={a.get('codec')} {a.get('sample_rate')}Hz {a.get('channels')}ch")
    if probe.get("duration") is not None:
        parts.append(f"duration={probe['duration']:.3f}s")
    if probe.get("bytes") is not None:
        parts.append(f"size={probe['bytes'] / 1024:.0f}KB")
    return "; ".join(parts) if parts else "unknown"


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------

def build_audio_filter(audios: list[str], duration: float, args: argparse.Namespace) -> str:
    """Build the filter_complex audio chain: optional mix, delay, gain, fades, pad, loudnorm."""
    parts = []
    if len(audios) > 1:
        ins = "".join(f"[{i + 1}:a]" for i in range(len(audios)))
        parts.append(f"{ins}amix=inputs={len(audios)}:normalize=0:dropout_transition=0[amixed]")
        cur = "[amixed]"
    else:
        cur = "[1:a]"
    chain = []
    if args.audio_delay > 0:
        ms = int(args.audio_delay * 1000)
        chain.append(f"adelay={ms}|{ms}")
    if args.audio_gain:
        chain.append(f"volume={args.audio_gain}dB")
    if args.audio_fade_in > 0:
        chain.append(f"afade=t=in:st=0:d={args.audio_fade_in}")
    if args.audio_fade_out > 0:
        start = max(0.0, duration - args.audio_fade_out)
        chain.append(f"afade=t=out:st={start:.3f}:d={args.audio_fade_out}")
    if args.loudnorm:
        chain.append("loudnorm=I=-15:TP=-1.5:LRA=11")
    chain.append("apad")
    parts.append(f"{cur}{','.join(chain)}[aout]")
    return ";".join(parts)


def encode_video(frames_dir: Path, frame_ext: str, total_out: int, fps: int, blur: int,
                 out_path: Path, args: argparse.Namespace) -> None:
    exe = resolve_tool("ffmpeg", args.ffmpeg)
    if not exe:
        die("E_NO_FFMPEG", f"ffmpeg ('{args.ffmpeg}') was not found.",
            hint="Frames are kept in the frames directory. Install ffmpeg with user approval, or encode "
                 "elsewhere with the command in references/render-recipes.md.")
    ext = out_path.suffix.lower()
    w, h = args.width, args.height
    chain: list[str] = []
    if blur > 1:
        # 180-degree shutter: average `blur` sub-frames, keep every blur-th result.
        chain += [f"tmix=frames={blur}", f"select='not(mod(n+1\\,{blur}))'", f"setpts=N/({fps}*TB)"]
    if ext == ".gif":
        chain += [f"fps={args.gif_fps}", f"scale={args.gif_width}:-2:flags=lanczos"]
    elif args.supersample > 1:
        chain += [f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709:out_range=tv"]
    else:
        # JPEG/PNG intermediates are full-range RGB; convert to limited-range BT.709 so the
        # output is plain yuv420p (yuvj420p shifts colors and breaks some players).
        chain += ["scale=out_color_matrix=bt709:out_range=tv"]

    cmd = [exe, "-y", "-hide_banner", "-loglevel", "error",
           "-framerate", str(fps * blur), "-start_number", "0",
           "-i", str(frames_dir / f"frame_%06d.{frame_ext}")]
    audios = args.audio or []

    if ext == ".gif":
        fc = (f"[0:v]{','.join(chain)},split[a][b];"
              f"[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a")
        cmd += ["-filter_complex", fc, "-loop", "0"]
    else:
        for a in audios:
            cmd += ["-i", str(a)]
        pix = "yuva420p" if (args.transparent and ext == ".webm") else "yuv420p"
        cmd += ["-vf", ",".join(chain + [f"format={pix}"])]
        if ext == ".webm":
            cmd += ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(min(63, args.crf + 12)), "-row-mt", "1"]
        else:
            cmd += ["-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
                    "-movflags", "+faststart"]
        cmd += ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        if audios:
            cmd += ["-filter_complex", build_audio_filter(audios, total_out / fps, args),
                    "-map", "0:v:0", "-map", "[aout]",
                    "-c:a", "libopus" if ext == ".webm" else "aac",
                    "-b:a", "192k", "-ar", "48000", "-shortest"]
        else:
            cmd += ["-an"]

    cmd += ["-r", str(fps), "-t", f"{total_out / fps:.6f}", str(out_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        die("E_FFMPEG_FAIL", f"ffmpeg failed (exit {proc.returncode}):\n{proc.stderr.strip()[-2000:]}",
            hint=f"Frames are kept in {frames_dir}. Fix the filter/encode error and re-run, or encode "
                 "manually with the command in references/render-recipes.md.")


# ---------------------------------------------------------------------------
# Frame rendering
# ---------------------------------------------------------------------------

def require_seek(info: dict) -> None:
    if not info.get("hasSeek") and not info.get("animations") and not info.get("smil"):
        die(
            "E_NO_SEEK",
            "This page has no window.__seek(ms), no CSS/Web Animations and no SVG SMIL animation to drive.",
            hint="Define window.__seek = (ms) => { ... } as a pure function of time before rendering video.",
        )


def resolve_workers(value, total_frames: int) -> int:
    if value in (None, "auto"):
        n = min(4, os.cpu_count() or 1, max(1, total_frames // 24))
        return max(1, n)
    try:
        n = int(value)
    except (TypeError, ValueError):
        die("E_BAD_ARGS", f"--workers expects an integer or 'auto', got {value!r}.", exit_code=EXIT_USAGE)
    return max(1, min(n, 16))


class FrameRenderer:
    """One browser + one page that renders a list of sub-frame indices.

    Each worker owns its own Playwright instance (the sync API is thread-affine), so
    parallel workers are independent processes-worth of state and cannot interfere.
    """

    def __init__(self, args, html_path: Path, skill_root: Path, frame_paths: list[Path],
                 fps: int, blur: int, density: float, errors: list, lock: threading.Lock):
        self.args = args
        self.html_path = html_path
        self.skill_root = skill_root
        self.frame_paths = frame_paths
        self.fps = fps
        self.blur = blur
        self.density = density
        self.errors = errors
        self.lock = lock
        self.info: dict = {}
        self.label = "unknown"

    def run(self, indices: list[int], on_frame=None, check_seek: bool = False) -> dict:
        pw = import_playwright()
        with pw() as p:
            browser, label = launch_browser(p, self.args.browser, self.args.browser_path, self.args.gpu)
            self.label = label
            server = SceneServer(self.html_path, self.skill_root, self.args.asset_roots or [],
                                 self.args.allow_net, self.errors, self.lock)
            context, page, info = open_scene(browser, server, self.args.width, self.args.height,
                                             self.density, self.args.timeout, self.errors, self.lock)
            self.info = info
            if check_seek:
                require_seek(info)
            try:
                for s in indices:
                    i, k = divmod(s, self.blur)
                    t = (i + 0.5 * k / self.blur) / self.fps
                    seek(page, t * 1000.0)
                    if self.args.frame_format == "png":
                        page.screenshot(path=str(self.frame_paths[s]), type="png",
                                        omit_background=self.args.transparent)
                    else:
                        page.screenshot(path=str(self.frame_paths[s]), type="jpeg",
                                        quality=self.args.frame_quality)
                    if on_frame:
                        on_frame(s)
            finally:
                context.close()
                browser.close()
        return info


def render_key_frames(args, html_path: Path, skill_root: Path, out_dir: Path,
                      times: list[float], errors: list) -> list[Path]:
    """Write full-resolution PNG stills at the given times (for vision inspection)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    pw = import_playwright()
    with pw() as p:
        browser, _label = launch_browser(p, args.browser, args.browser_path, args.gpu)
        server = SceneServer(html_path, skill_root, args.asset_roots or [], args.allow_net, errors)
        context, page, _info = open_scene(browser, server, args.width, args.height, 1.0,
                                          args.timeout, errors)
        try:
            for t in times:
                seek(page, t * 1000.0)
                path = out_dir / f"key_{t:05.2f}s.png"
                page.screenshot(path=str(path), type="png", omit_background=args.transparent)
                written.append(path)
        finally:
            context.close()
            browser.close()
    return written


def compute_cache_key(args, html_path: Path, skill_root: Path, out_path: Path,
                      fps: int, total_out: int, blur: int) -> str:
    """Hash everything that changes the pixels: scene bytes, params, and asset mtimes."""
    h = hashlib.sha256()
    h.update(f"v{VERSION}|{args.width}x{args.height}|fps={fps}|frames={total_out}|blur={blur}|"
             f"ss={args.supersample}|fmt={args.frame_format}|q={args.frame_quality}|"
             f"transparent={args.transparent}|gpu={args.gpu}".encode())
    h.update(html_path.read_bytes())
    out_resolved = out_path.resolve()
    out_stem = out_path.stem
    for root, limit in ((html_path.parent, 400), (skill_root / "assets", 200)):
        if not root.is_dir():
            continue
        count = 0
        for p in sorted(root.rglob("*")):
            if count >= limit:
                break
            if not p.is_file() or p.name.startswith("."):
                continue
            if p.resolve() == out_resolved or p.stem.startswith(out_stem):
                continue  # never fingerprint our own outputs
            try:
                st = p.stat()
            except OSError:
                continue
            h.update(f"{p.relative_to(root)}|{st.st_size}|{st.st_mtime_ns}".encode())
            count += 1
    return h.hexdigest()[:16]


# ---------------------------------------------------------------------------
# Still rendering
# ---------------------------------------------------------------------------

def downsample_image(data: bytes, width: int, height: int, suffix: str, quality: int) -> bytes:
    """Lanczos-downsample a supersampled screenshot to the final output size."""
    import io
    try:
        from PIL import Image  # type: ignore
    except Exception:
        die("E_NO_PILLOW", "--supersample needs Pillow for the downsample step.",
            hint="Ask the user before 'python -m pip install pillow', or drop --supersample.")
    with Image.open(io.BytesIO(data)) as im:
        im = im.resize((width, height), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        if suffix == ".png":
            im.save(buf, format="PNG", optimize=True)
        else:
            im.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
        return buf.getvalue()


def render_still(args, html_path: Path, out_path: Path, skill_root: Path,
                 errors: list, log) -> dict:
    suffix = out_path.suffix.lower()
    density = args.scale * args.supersample
    out_w, out_h = round(args.width * args.scale), round(args.height * args.scale)
    t0 = time.time()
    pw = import_playwright()
    with pw() as p:
        browser, label = launch_browser(p, args.browser, args.browser_path, args.gpu)
        server = SceneServer(html_path, skill_root, args.asset_roots or [], args.allow_net, errors)
        context, page, info = open_scene(browser, server, args.width, args.height, density,
                                         args.timeout, errors)
        try:
            t = args.time or 0.0
            if t:
                seek(page, t * 1000.0)
            if suffix == ".png":
                data = page.screenshot(type="png", omit_background=args.transparent)
            else:
                data = page.screenshot(type="jpeg", quality=args.quality)
        finally:
            context.close()
            browser.close()
    render_s = time.time() - t0
    if args.supersample > 1:
        data = downsample_image(data, out_w, out_h, suffix, args.quality)
    out_path.write_bytes(data)
    return {
        "browser": label, "render_s": round(render_s, 2), "width": out_w, "height": out_h,
        "bytes": len(data), "info": info, "frames": 1, "workers": 1,
    }


# ---------------------------------------------------------------------------
# Video rendering
# ---------------------------------------------------------------------------

def render_video(args, html_path: Path, out_path: Path, skill_root: Path,
                 errors: list, log, started: float) -> dict:
    fps = args.fps
    total_out = max(1, round(args.duration * fps))
    blur = args.motion_blur
    total_sub = total_out * blur
    density = args.supersample
    frame_ext = args.frame_format
    if args.transparent and out_path.suffix.lower() == ".webm":
        frame_ext = "png"  # alpha needs PNG intermediates

    cache_key = None
    if args.cache_dir:
        cache_key = compute_cache_key(args, html_path, skill_root, out_path, fps, total_out, blur)
        frames_dir = Path(args.cache_dir).expanduser().resolve() / cache_key
        frames_dir.mkdir(parents=True, exist_ok=True)
    elif args.frames_dir:
        frames_dir = Path(args.frames_dir).expanduser().resolve()
        frames_dir.mkdir(parents=True, exist_ok=True)
        for pattern in ("frame_*.png", "frame_*.jpg"):
            for old in frames_dir.glob(pattern):
                try:
                    old.unlink()
                except OSError:
                    pass
    else:
        frames_dir = Path(tempfile.mkdtemp(prefix="code2vid_frames_"))
    keep_frames = bool(args.frames_dir or args.cache_dir)

    frame_paths = [frames_dir / f"frame_{s:06d}.{frame_ext}" for s in range(total_sub)]
    reuse = bool(args.cache_dir) and not args.no_cache_reuse
    todo = [s for s in range(total_sub)
            if not (reuse and frame_paths[s].is_file() and frame_paths[s].stat().st_size > 0)]
    cached = total_sub - len(todo)
    if cached:
        log(f"cache: reusing {cached}/{total_sub} frames from {frames_dir}")

    workers = resolve_workers(args.workers, len(todo))
    lock = threading.Lock()
    done = {"n": 0}
    step = max(1, len(todo) // 20)

    def on_frame(_s: int) -> None:
        with lock:
            done["n"] += 1
            n = done["n"]
        if n % step == 0 or n == len(todo):
            log(f"frame {n}/{len(todo)} ({n * 100 // max(1, len(todo))}%)")

    t_render = time.time()
    if todo:
        if workers == 1:
            renderer = FrameRenderer(args, html_path, skill_root, frame_paths, fps, blur,
                                     density, errors, lock)
            info = renderer.run(todo, on_frame, check_seek=True)
            label = renderer.label
        else:
            probe = FrameRenderer(args, html_path, skill_root, [], fps, 1, 1.0, errors, lock)
            info = probe.run([], None)
            label = probe.label
            require_seek(info)
            chunks = [todo[w::workers] for w in range(workers)]
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futures = [ex.submit(FrameRenderer(args, html_path, skill_root, frame_paths, fps,
                                                   blur, density, errors, lock).run, chunk, on_frame)
                           for chunk in chunks if chunk]
                for fut in futures:
                    fut.result()
    else:
        info, label = {}, "cache"
    render_s = time.time() - t_render

    if args.contact_sheet:
        k = max(2, min(args.sheet_frames, total_out))
        idxs = sorted({round(i * (total_out - 1) / (k - 1)) for i in range(k)})
        cs_path = Path(args.contact_sheet).expanduser().resolve()
        if make_contact_sheet(frame_paths, idxs, fps, cs_path, args.sheet_cols,
                              args.sheet_width, blur):
            log(f"contact sheet -> {cs_path}")

    key_paths: list[Path] = []
    if args.key_frames:
        if args.key_times:
            try:
                times = [float(x) for x in args.key_times.split(",") if x.strip()]
            except ValueError:
                die("E_BAD_ARGS", f"--key-times expects comma-separated seconds, got {args.key_times!r}.",
                    exit_code=EXIT_USAGE)
        else:
            times = [0.0, round(args.duration / 2, 3), round(max(0.0, args.duration - 1 / fps), 3)]
        key_paths = render_key_frames(args, html_path, skill_root,
                                      Path(args.key_frames).expanduser().resolve(), times, errors)
        log(f"key frames -> {args.key_frames} ({len(key_paths)})")

    t_encode = time.time()
    encode_video(frames_dir, frame_ext, total_out, fps, blur, out_path, args)
    encode_s = time.time() - t_encode

    probe = probe_media(out_path, args.ffprobe, args.ffmpeg)
    if probe and probe.get("duration") is not None:
        drift = abs(probe["duration"] - total_out / fps)
        if drift > 0.15:
            print(f"[code2vid] WARN duration drift: expected {total_out / fps:.3f}s, "
                  f"probe says {probe['duration']:.3f}s", file=sys.stderr)

    if not keep_frames:
        shutil.rmtree(frames_dir, ignore_errors=True)

    return {
        "browser": label, "render_s": round(render_s, 2), "encode_s": round(encode_s, 2),
        "width": args.width, "height": args.height, "frames": total_out, "subframes": total_sub,
        "workers": workers, "cached_frames": cached,
        "frames_dir": str(frames_dir) if keep_frames else None,
        "cache_key": cache_key, "probe": probe, "info": info,
        "key_frames": [str(p) for p in key_paths],
        "bytes": out_path.stat().st_size if out_path.is_file() else 0,
    }


# ---------------------------------------------------------------------------
# Validation + entry point
# ---------------------------------------------------------------------------

def validate_args(args, mode: str, suffix: str) -> None:
    def bad(msg: str, hint: str | None = None) -> None:
        die("E_BAD_ARGS", msg, hint=hint, exit_code=EXIT_USAGE)

    if args.width < 16 or args.height < 16:
        bad("--width and --height must be at least 16 px.")
    if args.width > 8192 or args.height > 8192:
        bad("--width/--height above 8192 px are not supported.")
    if not 1 <= args.fps <= 120:
        bad("--fps must be between 1 and 120.")
    if not 0 <= args.crf <= 51:
        bad("--crf must be between 0 and 51.")
    if not 0.25 <= args.scale <= 4:
        bad("--scale must be between 0.25 and 4.")
    if not 1 <= args.supersample <= 4:
        bad("--supersample must be between 1 and 4.")
    if not 1 <= args.motion_blur <= 16:
        bad("--motion-blur must be between 1 and 16.")
    if not 1 <= args.frame_quality <= 100:
        bad("--frame-quality must be between 1 and 100.")
    if not 1 <= args.quality <= 100:
        bad("--quality must be between 1 and 100.")
    if args.time is not None and args.time < 0:
        bad("--time must be >= 0.")
    if args.timeout <= 0 or args.frame_timeout <= 0:
        bad("--timeout and --frame-timeout must be positive.")
    if args.sheet_frames < 2:
        bad("--sheet-frames must be at least 2.")
    if args.sheet_cols < 1:
        bad("--sheet-cols must be at least 1.")
    if args.sheet_width < 64:
        bad("--sheet-width must be at least 64.")
    if args.gif_fps < 1 or args.gif_width < 16:
        bad("--gif-fps and --gif-width must be positive.")

    if mode == "still":
        if args.audio:
            bad("--audio only applies to video output.")
        if args.contact_sheet or args.frames_dir or args.key_frames:
            bad("--contact-sheet, --frames-dir and --key-frames only apply to video output.")
        if args.transparent and suffix != ".png":
            bad("--transparent is supported only for .png stills (or .webm video).")
        render_pixels = (round(args.width * args.scale * args.supersample)
                         * round(args.height * args.scale * args.supersample))
    else:
        if args.duration is None or args.duration <= 0:
            bad("Video output requires --duration (seconds), e.g. --duration 6.")
        if args.duration > 600:
            bad("--duration above 600 s is refused; render in segments.")
        if args.width % 2 or args.height % 2:
            bad("H.264/yuv420p needs even dimensions. Adjust --width/--height (e.g. 1080x1920, 1920x1080).")
        total = round(args.duration * args.fps)
        if total > args.max_frames:
            bad(f"{total} frames exceeds --max-frames {args.max_frames}.",
                hint="Lower --duration/--fps or raise --max-frames deliberately.")
        if args.transparent and suffix != ".webm":
            bad("--transparent video is supported only for .webm output (VP9 alpha).")
        for a in (args.audio or []):
            if not Path(a).expanduser().is_file():
                bad(f"Audio file not found: {a}")
        render_pixels = round(args.width * args.supersample) * round(args.height * args.supersample)

    if render_pixels > args.max_pixels:
        bad(f"Render size {render_pixels / 1e6:.1f} MP exceeds --max-pixels {args.max_pixels / 1e6:.1f} MP.",
            hint="Lower --scale/--supersample/--width/--height, or raise --max-pixels deliberately.")


def dedupe_errors(errors: list) -> list[tuple[str, str]]:
    seen: set[tuple[str, str]] = set()
    out: list[tuple[str, str]] = []
    for kind, msg in errors:
        key = (kind, msg)
        if key not in seen:
            seen.add(key)
            out.append(key)
    return out


def build_metadata(args, html_path: Path, out_path: Path, mode: str, result: dict,
                   errors: list, started: float) -> dict:
    return {
        "tool": "code2vid",
        "version": VERSION,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "mode": args.mode or "default",
        "kind": mode,
        "scene": {
            "path": str(html_path),
            "sha256": hashlib.sha256(html_path.read_bytes()).hexdigest()[:16],
            "bytes": html_path.stat().st_size,
        },
        "params": {
            "width": args.width, "height": args.height, "scale": args.scale,
            "supersample": args.supersample, "fps": args.fps, "duration": args.duration,
            "motion_blur": args.motion_blur, "crf": args.crf, "preset": args.preset,
            "frame_format": args.frame_format, "frame_quality": args.frame_quality,
            "transparent": args.transparent, "workers": args.workers, "gpu": args.gpu,
            "allow_net": args.allow_net, "audio": args.audio or [],
        },
        "output": {
            "path": str(out_path), "bytes": result.get("bytes", 0),
            "width": result.get("width"), "height": result.get("height"),
        },
        "result": {k: v for k, v in result.items() if k != "info"},
        "page": result.get("info") or {},
        "errors": [{"kind": k, "message": m} for k, m in dedupe_errors(errors)],
        "elapsed_s": round(time.time() - started, 2),
    }


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    explicit = {k: getattr(args, k) is not None for k in
                ("scale", "crf", "preset", "frame_quality", "supersample", "motion_blur",
                 "frame_format", "workers")}
    resolve_defaults(args)

    html_path = Path(args.html).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    skill_root = Path(__file__).resolve().parent.parent
    suffix = out_path.suffix.lower()
    mode = "still" if suffix in STILL_EXTS else "video" if suffix in VIDEO_EXTS else None
    if mode is None:
        die("E_BAD_ARGS", f"Unsupported output extension '{suffix}'.",
            hint="Use .png/.jpg/.jpeg for stills or .mp4/.webm/.gif for video.", exit_code=EXIT_USAGE)
    if not html_path.is_file():
        die("E_BAD_ARGS", f"HTML file not found: {html_path}", exit_code=EXIT_USAGE)
    args.asset_roots = [Path(p).expanduser().resolve() for p in (args.asset_root or [])]
    if mode == "video":
        if explicit["scale"] and args.scale != 1:
            die("E_BAD_ARGS",
                "Video renders at its native --width/--height (scale 1). "
                "Increase --width/--height for higher resolution.", exit_code=EXIT_USAGE)
        args.scale = 1.0
    validate_args(args, mode, suffix)

    json_mode = args.json

    def log(msg: str) -> None:
        if args.quiet:
            return
        print(f"[code2vid] {msg}", file=sys.stderr if json_mode else sys.stdout, flush=True)

    errors: list = []
    started = time.time()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if mode == "still":
        result = render_still(args, html_path, out_path, skill_root, errors, log)
    else:
        result = render_video(args, html_path, out_path, skill_root, errors, log, started)

    unique = dedupe_errors(errors)
    for kind, msg in unique:
        print(f"[code2vid] WARN {kind}: {msg}", file=sys.stderr)
    if unique and args.strict:
        die("E_PAGE_ERROR", f"{len(unique)} page error(s) captured and --strict is set.",
            hint="Fix the reported script/asset errors and re-render.")

    meta = build_metadata(args, html_path, out_path, mode, result, errors, started)
    if args.metadata:
        Path(args.metadata).expanduser().resolve().write_text(
            json.dumps(meta, indent=2), encoding="utf-8")
    if json_mode:
        print(json.dumps(meta, indent=2))
        return

    elapsed = time.time() - started
    if mode == "still":
        print(f"[code2vid] OK still  {out_path}")
        print(f"[code2vid] size={result['width']}x{result['height']}px  viewport={args.width}x{args.height}  "
              f"scale={args.scale}  supersample={args.supersample}  browser={result['browser']}  "
              f"time={args.time or 0}s")
    else:
        print(f"[code2vid] OK video  {out_path}")
        print(f"[code2vid] {result['frames']} frames  {args.fps}fps  {args.width}x{args.height}  "
              f"duration={result['frames'] / args.fps:.3f}s  crf={args.crf}  blur={args.motion_blur}  "
              f"workers={result['workers']}  browser={result['browser']}")
        if result.get("probe"):
            print(f"[code2vid] probe: {describe_probe(result['probe'])}")
    print(f"[code2vid] elapsed={elapsed:.1f}s")


if __name__ == "__main__":
    main()
