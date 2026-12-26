#!/usr/bin/env python
"""code2vid QA: objective automated checks for a scene and its rendered output.

Separates what a machine can prove (layout, contrast, blank/frozen frames, determinism,
JS errors, file specs) from what only eyes can judge (taste, hierarchy, mood). Run it
before and after every render; it exits 1 when a P0 (blocking) issue is found.

Usage:
  qa_check.py --html poster.html --width 1080 --height 1350 --out poster.png
  qa_check.py --html teaser.html --width 1080 --height 1920 --duration 6 --out teaser.mp4
  qa_check.py --html teaser.html --width 1080 --height 1920 --times 0,1.5,3,5.9 --json
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_html as R  # noqa: E402  (shared browser + virtual-origin machinery)

# ---------------------------------------------------------------------------
# In-page probes
# ---------------------------------------------------------------------------

LAYOUT_JS = r"""
([w, h, opts]) => {
  const issues = [];
  const texts = [];
  const boxes = [];
  const minPx = Math.min(w, h) * 0.022;
  const label = (el) => '"' + (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40) + '"';
  const effOpacity = (el) => {
    let o = 1;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.display === 'none' || s.visibility === 'hidden') return 0;
      o *= parseFloat(s.opacity);
    }
    return o;
  };
  // Visible area of an element: intersected with every ancestor that clips overflow.
  // Mask-reveal animations translate text inside an overflow:hidden box; without this
  // the hidden part of the glyphs would be reported as overlapping the next element.
  const clipRect = (el) => {
    let r = null;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.overflow !== 'visible' || s.overflowX !== 'visible' || s.overflowY !== 'visible') {
        const b = e.getBoundingClientRect();
        r = r ? { left: Math.max(r.left, b.left), top: Math.max(r.top, b.top),
                  right: Math.min(r.right, b.right), bottom: Math.min(r.bottom, b.bottom) }
              : { left: b.left, top: b.top, right: b.right, bottom: b.bottom };
      }
    }
    return r;
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('[data-qa="ignore"], script, style, noscript')) continue;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
    if (!own.length) continue;
    const op = effOpacity(el);
    if (op < 0.05) continue;
    const range = document.createRange();
    const rects = [];
    for (const n of own) { range.selectNodeContents(n); rects.push(...range.getClientRects()); }
    const cs = getComputedStyle(el);
    let size = parseFloat(cs.fontSize);
    const m = el.getScreenCTM ? el.getScreenCTM() : null;
    if (m) size *= Math.hypot(m.a, m.b);
    const weight = parseInt(cs.fontWeight, 10) || 400;
    const clip = clipRect(el);
    for (const raw of rects) {
      if (raw.width < 1 || raw.height < 1) continue;
      let r = raw;
      if (clip) {
        const left = Math.max(raw.left, clip.left), top = Math.max(raw.top, clip.top);
        const right = Math.min(raw.right, clip.right), bottom = Math.min(raw.bottom, clip.bottom);
        if (right - left < 1 || bottom - top < 1) continue;   // fully clipped: not visible
        r = { left, top, right, bottom, width: right - left, height: bottom - top };
      }
      if (r.right > w + 1 || r.bottom > h + 1 || r.left < -1 || r.top < -1)
        issues.push({ sev: 'P0', code: 'text-off-canvas', msg: 'text leaves the canvas: ' + label(el) });
      boxes.push({ el, r });
      texts.push({ label: label(el), x: r.left, y: r.top, w: r.width, h: r.height,
                   color: cs.color, size, weight, opacity: op });
    }
    if (size < minPx)
      issues.push({ sev: 'P1', code: 'text-too-small',
                    msg: 'text smaller than ' + Math.ceil(minPx) + 'px: ' + label(el) });
    if (cs.overflow !== 'visible' &&
        (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2))
      issues.push({ sev: 'P0', code: 'text-clipped', msg: 'text is clipped by its box: ' + label(el) });
  }
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i], b = boxes[j];
      if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const x = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const y = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (x <= 0 || y <= 0) continue;
      const small = Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
      if (x * y > small * 0.15)
        issues.push({ sev: 'P1', code: 'text-overlap',
                      msg: 'text overlaps: ' + label(a.el) + ' and ' + label(b.el) });
    }
  }
  if (opts.safeArea) {
    for (const t of texts) {
      if (t.y < h * 0.12 || t.y + t.h > h * 0.75 || t.x + t.w > w * 0.94)
        issues.push({ sev: 'P1', code: 'safe-area', msg: 'text outside the 9:16 safe area: ' + t.label });
    }
  }
  return { issues, texts };
}
"""

HIDE_TEXT_JS = r"""
() => {
  const id = '__c2v_hide_text__';
  if (document.getElementById(id)) return true;
  const st = document.createElement('style');
  st.id = id;
  st.textContent = '* { color: transparent !important; -webkit-text-fill-color: transparent !important;' +
                   ' text-shadow: none !important; } svg text, svg tspan { fill: transparent !important; }';
  document.head.appendChild(st);
  return true;
}
"""

SHOW_TEXT_JS = r"""
() => { const el = document.getElementById('__c2v_hide_text__'); if (el) el.remove(); return true; }
"""

FIX_HINTS = {
    "text-off-canvas": "Move the element inside the canvas or reduce its size; only backgrounds may bleed.",
    "text-clipped": "Give the box more room, cut 20-30% of the copy, or step down one type size.",
    "text-too-small": "Raise the size to the next modular-scale step; never ship unreadable text.",
    "text-overlap": "Reposition one element, add spacing, or remove the collision.",
    "safe-area": "Keep critical text inside top 12% / bottom 25% / right 6% for 9:16.",
    "low-contrast": "Darken the backdrop locally, add a plate, or raise text luminance (body >= 4.5:1, large >= 3:1).",
    "blank-frame": "Check that assets loaded and that __seek draws something at this time.",
    "frozen-frames": "If this is not a deliberate hold, animate something between these times.",
    "nothing-moves": "Drive at least one property from __seek(ms); the page renders identical frames.",
    "not-deterministic": "Remove Math.random(), Date.now() and state carried between frames.",
    "js-error": "Fix the script error; a thrown exception leaves the frame partially drawn.",
    "missing-asset": "Save the file locally next to the scene (or under --asset-root).",
    "network-blocked": "Download the asset locally; remote URLs break determinism and offline renders.",
    "wrong-size": "Re-render at the target size instead of upscaling.",
    "wrong-duration": "Check --duration/--fps; frames = round(duration * fps).",
    "wrong-fps": "Check --fps and the encoder -r value.",
    "wrong-codec": "Use the default libx264/yuv420p path for MP4.",
    "audio-missing": "Pass --audio, or accept a silent video and say so in the reply.",
}


def hint_for(code: str) -> str:
    return FIX_HINTS.get(code, "")


# ---------------------------------------------------------------------------
# Colour maths
# ---------------------------------------------------------------------------

def parse_css_color(value: str) -> tuple[int, int, int, float] | None:
    """Parse 'rgb(r, g, b)' / 'rgba(r, g, b, a)' into (r, g, b, alpha)."""
    if not value:
        return None
    v = value.strip().lower()
    if v.startswith("rgb"):
        inner = v[v.find("(") + 1:v.rfind(")")]
        parts = [p.strip() for p in inner.replace("/", ",").split(",") if p.strip()]
        try:
            nums = [float(p) for p in parts[:3]]
            alpha = float(parts[3]) if len(parts) > 3 else 1.0
            return int(nums[0]), int(nums[1]), int(nums[2]), alpha
        except (ValueError, IndexError):
            return None
    return None


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def blend(fg: tuple[int, int, int], bg: tuple[int, int, int], alpha: float) -> tuple[int, int, int]:
    return tuple(int(round(f * alpha + b * (1 - alpha))) for f, b in zip(fg, bg))  # type: ignore[return-value]


def median_color(img, box: tuple[float, float, float, float]) -> tuple[int, int, int] | None:
    from PIL import Image  # type: ignore
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(img.width, x1), min(img.height, y1)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None
    crop = img.crop((x0, y0, x1, y1)).convert("RGB")
    crop = crop.resize((max(1, min(24, crop.width)), max(1, min(24, crop.height))), Image.BOX)
    # Pillow 12 deprecates getdata(); get_flattened_data() exists from Pillow 12.1.
    if hasattr(crop, "get_flattened_data"):
        px = list(crop.get_flattened_data())
    else:
        px = list(crop.getdata())
    if not px:
        return None
    n = len(px) // 2
    return (sorted(p[0] for p in px)[n], sorted(p[1] for p in px)[n], sorted(p[2] for p in px)[n])


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def sample_times(args) -> list[float]:
    if args.times:
        return [float(x) for x in args.times.split(",") if x.strip()]
    if args.duration:
        n = max(2, args.samples)
        last = max(0.0, args.duration - 1.0 / args.fps)
        return sorted({round(i * last / (n - 1), 3) for i in range(n)})
    return [0.0]


def check_scene(args, issues: list, notes: list) -> None:
    """Open the scene, sample frames, and run layout/contrast/frame checks."""
    import io
    from PIL import Image, ImageChops, ImageStat  # type: ignore

    html_path = Path(args.html).expanduser().resolve()
    skill_root = Path(__file__).resolve().parent.parent
    errors: list = []
    times = sample_times(args)
    safe_area = args.safe_area if args.safe_area is not None else (
        args.height > args.width * 1.6 and len(times) > 1)

    pw = R.import_playwright()
    with pw() as p:
        browser, _label = R.launch_browser(p, args.browser, args.browser_path, False)
        server = R.SceneServer(html_path, skill_root,
                               [Path(x).expanduser().resolve() for x in (args.asset_root or [])],
                               args.allow_net, errors)
        context, page, info = R.open_scene(browser, server, args.width, args.height, 1.0,
                                           args.timeout, errors)
        try:
            frames: list[tuple[float, object]] = []
            for t in times:
                try:
                    R.seek(page, t * 1000.0)
                except SystemExit:
                    issues.append({"sev": "P0", "code": "js-error", "t": t,
                                   "msg": "window.__seek(ms) threw an exception; the frame is incomplete"})
                    break
                layout = page.evaluate(LAYOUT_JS, [args.width, args.height, {"safeArea": bool(safe_area)}])
                for it in layout["issues"]:
                    issues.append({"sev": it["sev"], "code": it["code"], "msg": it["msg"], "t": t})

                shot = page.screenshot(type="png")
                img = Image.open(io.BytesIO(shot)).convert("RGB")
                frames.append((t, img))
                if max(ImageStat.Stat(img).stddev) < 2:
                    issues.append({"sev": "P0", "code": "blank-frame",
                                   "msg": "frame is blank or one flat colour", "t": t})

                if layout["texts"] and not args.no_contrast:
                    page.evaluate(HIDE_TEXT_JS)
                    bg_shot = page.screenshot(type="png")
                    page.evaluate(SHOW_TEXT_JS)
                    bg_img = Image.open(io.BytesIO(bg_shot)).convert("RGB")
                    for tx in layout["texts"]:
                        if tx["opacity"] < 0.85:
                            continue  # mid-fade text: contrast is not meaningful yet
                        parsed = parse_css_color(tx["color"])
                        if not parsed:
                            continue
                        r, g, b, a = parsed
                        bg = median_color(bg_img, (tx["x"], tx["y"], tx["x"] + tx["w"], tx["y"] + tx["h"]))
                        if bg is None:
                            continue
                        fg = blend((r, g, b), bg, max(0.0, min(1.0, a * tx["opacity"])))
                        ratio = contrast_ratio(fg, bg)
                        large = tx["size"] >= 24 or (tx["size"] >= 18.66 and tx["weight"] >= 700)
                        need = 3.0 if large else 4.5
                        if ratio < need:
                            issues.append({
                                "sev": "P1", "code": "low-contrast", "t": t,
                                "msg": f"contrast {ratio:.1f}:1 (needs {need}:1) for {tx['label']}",
                            })

            if len(frames) > 1:
                diffs = [ImageChops.difference(frames[i][1], frames[i + 1][1]).getbbox()
                         for i in range(len(frames) - 1)]
                if all(d is None for d in diffs):
                    issues.append({"sev": "P0", "code": "nothing-moves", "t": None,
                                   "msg": "every sampled frame is identical"})
                else:
                    for i, d in enumerate(diffs):
                        if d is None:
                            issues.append({
                                "sev": "P2", "code": "frozen-frames", "t": frames[i][0],
                                "msg": f"identical frames between t={frames[i][0]:.2f}s and "
                                       f"t={frames[i + 1][0]:.2f}s (fine if a deliberate hold)",
                            })

                mid = times[len(times) // 2]
                try:
                    R.seek(page, mid * 1000.0)
                    first = Image.open(io.BytesIO(page.screenshot(type="png"))).convert("RGB")
                    R.seek(page, 0.0)
                    page.screenshot(type="png")
                    R.seek(page, mid * 1000.0)
                    again = Image.open(io.BytesIO(page.screenshot(type="png"))).convert("RGB")
                    if ImageChops.difference(first, again).convert("L").getextrema()[1] > 32:
                        issues.append({
                            "sev": "P0", "code": "not-deterministic", "t": mid,
                            "msg": "the same time rendered twice differs (state carried between frames)",
                        })
                except SystemExit:
                    pass  # already reported by the seek loop above
        finally:
            context.close()
            browser.close()

    code_map = {"pageerror": "js-error", "console": "js-error", "ready": "js-error",
                "missing": "missing-asset", "network": "network-blocked"}
    for kind, msg in R.dedupe_errors(errors):
        code = code_map.get(kind, "js-error")
        sev = "P0" if code in ("js-error", "missing-asset") else "P1"
        issues.append({"sev": sev, "code": code, "msg": msg, "t": None})

    notes.append(f"page: seek={info.get('hasSeek')} animations={info.get('animations')} "
                 f"smil={info.get('smil')} times={','.join(f'{t:.2f}' for t in times)}")


def check_output(args, issues: list, notes: list) -> None:
    """Verify the rendered file's technical facts (dimensions, duration, fps, codec)."""
    if not args.out:
        return
    out = Path(args.out).expanduser().resolve()
    if not out.is_file():
        issues.append({"sev": "P0", "code": "missing-output", "t": None,
                       "msg": f"output file not found: {out}"})
        return
    suffix = out.suffix.lower()
    if suffix in R.STILL_EXTS:
        try:
            from PIL import Image  # type: ignore
            with Image.open(out) as im:
                w, h = im.size
        except Exception as exc:
            issues.append({"sev": "P0", "code": "missing-output", "t": None,
                           "msg": f"cannot open image: {exc}"})
            return
        notes.append(f"still {w}x{h}px, {out.stat().st_size / 1024:.0f}KB")
        if abs((w / h) - (args.width / args.height)) > 0.01:
            issues.append({"sev": "P0", "code": "wrong-size", "t": None,
                           "msg": f"aspect {w}x{h} does not match {args.width}x{args.height}"})
        if w < args.width or h < args.height:
            issues.append({"sev": "P1", "code": "wrong-size", "t": None,
                           "msg": f"output {w}x{h} is smaller than the requested {args.width}x{args.height}"})
        return

    probe = R.probe_media(out, args.ffprobe, args.ffmpeg)
    if not probe:
        notes.append("ffprobe unavailable; skipped container checks")
        return
    notes.append(R.describe_probe(probe))
    v = probe.get("video") or {}
    if v.get("width") != args.width or v.get("height") != args.height:
        issues.append({"sev": "P0", "code": "wrong-size", "t": None,
                       "msg": f"video is {v.get('width')}x{v.get('height')}, expected {args.width}x{args.height}"})
    if args.duration:
        expected = round(args.duration * args.fps) / args.fps
        if probe.get("duration") is not None and abs(probe["duration"] - expected) > 0.15:
            issues.append({"sev": "P0", "code": "wrong-duration", "t": None,
                           "msg": f"duration {probe['duration']}s, expected {expected:.3f}s"})
        if v.get("frames") and abs(int(v["frames"]) - round(args.duration * args.fps)) > 1:
            issues.append({"sev": "P1", "code": "wrong-duration", "t": None,
                           "msg": f"{v['frames']} frames, expected {round(args.duration * args.fps)}"})
    if v.get("fps") and v["fps"] != f"{args.fps}/1":
        issues.append({"sev": "P1", "code": "wrong-fps", "t": None,
                       "msg": f"fps {v['fps']}, expected {args.fps}/1"})
    if suffix == ".mp4" and v.get("codec") != "h264":
        issues.append({"sev": "P1", "code": "wrong-codec", "t": None,
                       "msg": f"codec {v.get('codec')}, expected h264"})
    if v.get("pix_fmt") not in ("yuv420p", "yuva420p"):
        issues.append({"sev": "P1", "code": "wrong-codec", "t": None,
                       "msg": f"pix_fmt {v.get('pix_fmt')}, expected yuv420p"})
    if args.expect_audio and not probe.get("audio"):
        issues.append({"sev": "P1", "code": "audio-missing", "t": None,
                       "msg": "no audio stream in the output"})


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="qa_check.py",
        description="Objective automated QA for a code2vid scene and its rendered output.",
        epilog="Exit code 0 = no blocking issue, 1 = P0 found (or P1 with --strict).",
    )
    p.add_argument("--html", required=True, help="Scene HTML file to inspect.")
    p.add_argument("--width", type=int, required=True, help="Scene width in CSS pixels.")
    p.add_argument("--height", type=int, required=True, help="Scene height in CSS pixels.")
    p.add_argument("--out", default=None, help="Rendered file to verify (.png/.jpg/.mp4/.webm/.gif).")
    p.add_argument("--times", default=None, help="Comma-separated times (s) to sample.")
    p.add_argument("--duration", type=float, default=None, help="Video duration; enables multi-time sampling.")
    p.add_argument("--fps", type=int, default=30, help="Video fps (default 30).")
    p.add_argument("--samples", type=int, default=6, help="Samples across --duration (default 6).")
    p.add_argument("--no-contrast", action="store_true", help="Skip the measured contrast check.")
    p.add_argument("--safe-area", dest="safe_area", action="store_true", default=None,
                   help="Force the 9:16 safe-area check on.")
    p.add_argument("--no-safe-area", dest="safe_area", action="store_false",
                   help="Force the 9:16 safe-area check off.")
    p.add_argument("--expect-audio", action="store_true", help="Fail if the video has no audio stream.")
    p.add_argument("--allow-net", action="store_true", help="Allow external requests (default blocked).")
    p.add_argument("--asset-root", action="append", default=None, help="Extra asset directory (repeatable).")
    p.add_argument("--browser", choices=["auto", "chrome", "msedge", "chromium"], default="auto")
    p.add_argument("--browser-path", default=None)
    p.add_argument("--ffmpeg", default="ffmpeg")
    p.add_argument("--ffprobe", default=None)
    p.add_argument("--timeout", type=float, default=30.0)
    p.add_argument("--json", action="store_true", help="Print a JSON report.")
    p.add_argument("--strict", action="store_true", help="Treat P1 issues as failures too.")
    p.add_argument("--quiet", action="store_true", help="Suppress the notes lines.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    issues: list = []
    notes: list = []
    check_scene(args, issues, notes)
    check_output(args, issues, notes)

    seen: set[tuple[str, str]] = set()
    unique: list = []
    for it in issues:
        key = (it["code"], it["msg"])
        if key not in seen:
            seen.add(key)
            unique.append(it)
    order = {"P0": 0, "P1": 1, "P2": 2}
    unique.sort(key=lambda i: (order.get(i["sev"], 3), i["code"]))
    counts = {s: sum(1 for i in unique if i["sev"] == s) for s in ("P0", "P1", "P2")}
    ok = counts["P0"] == 0 and not (args.strict and counts["P1"] > 0)

    result = {
        "ok": ok,
        "summary": counts,
        "scene": str(Path(args.html).expanduser().resolve()),
        "size": [args.width, args.height],
        "issues": unique,
        "notes": notes,
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if not args.quiet:
            for n in notes:
                print(f"[qa] {n}")
        print(f"[qa] {'PASS' if ok else 'FAIL'}  P0={counts['P0']}  P1={counts['P1']}  P2={counts['P2']}")
        for it in unique:
            t = f" (t={it['t']:.2f}s)" if it.get("t") is not None else ""
            print(f"[qa] {it['sev']} {it['code']}: {it['msg']}{t}")
            hint = hint_for(it["code"])
            if hint:
                print(f"[qa]    fix: {hint}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
