#!/usr/bin/env python
"""Render the 12 code2vid benchmark videos (spec section 34) and verify them.

  python benchmarks/videos/render_videos.py            # all 12
  python benchmarks/videos/render_videos.py --only B01 B09
  python benchmarks/videos/render_videos.py --mode fast

Outputs: benchmarks/videos/results/output/<id>-<name>.mp4, previews/<id>-sheet.jpg,
results/run-<timestamp>.json. Every number comes from the renderer metadata or
ffprobe; nothing is invented.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RENDER = ROOT / "scripts" / "render_html.py"
TIMELINE = ROOT / "scripts" / "render_timeline.py"
MAKE_FOOTAGE = HERE / "make_footage.py"

BENCHMARKS = [
    {"id": "B01", "name": "wristwatch-ad", "engine": "scene",
     "scene": "assets/three/turntable.html", "width": 1080, "height": 1920, "fps": 30, "duration": 6},
    {"id": "B02", "name": "tech-launch", "engine": "scene",
     "scene": "benchmarks/videos/scenes/tech-launch.html", "width": 1920, "height": 1080, "fps": 30, "duration": 8},
    {"id": "B03", "name": "documentary", "engine": "timeline",
     "timeline": "benchmarks/videos/projects/documentary.json", "profile": "youtube-1080p"},
    {"id": "B04", "name": "kinetic-type", "engine": "scene",
     "scene": "benchmarks/videos/scenes/kinetic-type.html", "width": 1080, "height": 1920, "fps": 30, "duration": 6},
    {"id": "B05", "name": "scientific", "engine": "scene",
     "scene": "benchmarks/videos/scenes/scientific.html", "width": 1920, "height": 1080, "fps": 30, "duration": 8},
    {"id": "B06", "name": "gaming-montage", "engine": "timeline",
     "timeline": "benchmarks/videos/projects/montage.json", "profile": "youtube-1080p"},
    {"id": "B07", "name": "beat-viz", "engine": "scene",
     "scene": "benchmarks/videos/scenes/beat-viz.html", "width": 1080, "height": 1080, "fps": 30, "duration": 8},
    {"id": "B08", "name": "explainer", "engine": "scene",
     "scene": "benchmarks/videos/scenes/explainer.html", "width": 1920, "height": 1080, "fps": 30, "duration": 10},
    {"id": "B09", "name": "spaceship-flyby", "engine": "scene",
     "scene": "assets/three/flyby.html", "width": 1920, "height": 1080, "fps": 30, "duration": 8},
    {"id": "B10", "name": "smartphone-ad", "engine": "scene",
     "scene": "benchmarks/videos/scenes/smartphone-ad.html", "width": 1080, "height": 1920, "fps": 30, "duration": 6},
    {"id": "B11", "name": "multitrack-edit", "engine": "timeline",
     "timeline": "benchmarks/videos/projects/multitrack.json", "profile": "youtube-1080p"},
    {"id": "B12", "name": "infographic", "engine": "scene",
     "scene": "benchmarks/videos/scenes/infographic.html", "width": 1920, "height": 1080, "fps": 30, "duration": 8},
]


def run(cmd: list[str], timeout: int = 3600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def render_one(b: dict, out_dir: Path, preview_dir: Path, mode: str | None) -> dict:
    out = out_dir / f"{b['id']}-{b['name']}.mp4"
    meta = out_dir / f"{b['id']}.json"
    sheet = preview_dir / f"{b['id']}-sheet.jpg"
    if b["engine"] == "scene":
        cmd = [sys.executable, str(RENDER), "--html", str(ROOT / b["scene"]), "--out", str(out),
               "--width", str(b["width"]), "--height", str(b["height"]),
               "--fps", str(b["fps"]), "--duration", str(b["duration"]),
               "--contact-sheet", str(sheet), "--metadata", str(meta), "--quiet"]
    else:
        cmd = [sys.executable, str(TIMELINE), "--timeline", str(ROOT / b["timeline"]),
               "--out", str(out), "--profile", b["profile"],
               "--contact-sheet", str(sheet), "--metadata", str(meta), "--quiet"]
    if mode:
        cmd += ["--mode", mode]
    t0 = time.time()
    proc = run(cmd)
    wall = round(time.time() - t0, 2)
    result = {"id": b["id"], "name": b["name"], "engine": b["engine"],
              "status": "ok" if proc.returncode == 0 else "render-failed", "wall_s": wall}
    if proc.returncode != 0:
        result["error"] = (proc.stderr or proc.stdout).strip()[-600:]
        return result
    if meta.is_file():
        data = json.loads(meta.read_text(encoding="utf-8"))
        result["output"] = str(out.relative_to(ROOT))
        result["bytes"] = out.stat().st_size
        result["metadata"] = {k: data.get(k) for k in ("timings", "verification", "settings")
                              if k in data}
        if "result" in data:
            result["render_s"] = data["result"].get("render_s")
            result["encode_s"] = data["result"].get("encode_s")
            result["frames"] = data["result"].get("frames")
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render the 12 benchmark videos.")
    ap.add_argument("--only", nargs="*", help="benchmark ids (e.g. B01 B09)")
    ap.add_argument("--mode", default=None, help="quality mode (fast/balanced/professional/extreme)")
    ap.add_argument("--skip-footage", action="store_true", help="do not regenerate procedural assets")
    args = ap.parse_args(argv)

    if not args.skip_footage:
        print("[bench] generating procedural footage/audio ...", flush=True)
        proc = run([sys.executable, str(MAKE_FOOTAGE)])
        if proc.returncode:
            print(proc.stderr[-600:], file=sys.stderr)
            return 1

    out_dir = HERE / "results" / "output"
    preview_dir = HERE / "results" / "previews"
    out_dir.mkdir(parents=True, exist_ok=True)
    preview_dir.mkdir(parents=True, exist_ok=True)

    wanted = {x.upper() for x in args.only} if args.only else None
    results = []
    for b in BENCHMARKS:
        if wanted and b["id"] not in wanted:
            continue
        print(f"[bench] {b['id']} {b['name']} ({b['engine']}) ...", flush=True)
        r = render_one(b, out_dir, preview_dir, args.mode)
        results.append(r)
        if r["status"] == "ok":
            print(f"[bench]   ok  {r.get('bytes', 0) / 1024:.0f} KB  wall={r['wall_s']}s", flush=True)
        else:
            print(f"[bench]   FAILED: {r.get('error', '')[:200]}", flush=True)

    ok = [r for r in results if r["status"] == "ok"]
    payload = {
        "tool": "code2vid",
        "suite": "benchmark-videos-v1",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "machine": {"platform": platform.platform(), "python": platform.python_version()},
        "mode": args.mode or "default",
        "summary": {"total": len(results), "ok": len(ok),
                    "failed": len(results) - len(ok),
                    "total_bytes": sum(r.get("bytes", 0) for r in ok)},
        "results": results,
    }
    out = HERE / "results" / f"run-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[bench] {len(ok)}/{len(results)} rendered -> {out}")
    return 0 if len(ok) == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

