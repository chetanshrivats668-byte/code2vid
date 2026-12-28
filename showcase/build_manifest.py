#!/usr/bin/env python
"""Build showcase/manifest.json from the latest benchmark-video run.

Reads benchmarks/videos/results/run-*.json (real measured data) and writes a
manifest the showcase page renders. No fabricated numbers: every field comes
from the run JSON or the filesystem.

  python showcase/build_manifest.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "benchmarks" / "videos" / "results"

DESCRIPTIONS = {
    "B01": ("Premium cinematic wristwatch ad", "Three.js turntable, PBR metal, studio lighting, slow orbit + push-in."),
    "B02": ("Futuristic technology launch", "Dark stage, glowing ring hero, spec row, CTA hold. Scene renderer."),
    "B03": ("Documentary-style sequence", "Three procedural clips, crossfades, title + lower third, score. Timeline engine."),
    "B04": ("Kinetic typography", "Masked line reveals with staggered outExpo, accent rule, grain."),
    "B05": ("Animated scientific explanation", "Rayleigh scattering diagram drawn on canvas with progressive reveals."),
    "B06": ("Gaming-style montage", "Fast cuts, speed ramps, slide transitions, callouts, 120 BPM beat sync. Timeline engine."),
    "B07": ("Beat-synchronized music visualization", "Radial bars pulsing on a 120 BPM grid, downbeat rings, beat dots."),
    "B08": ("Educational explainer", "How HTTPS works: three steps + recap, animated packet, step captions."),
    "B09": ("Cinematic 3D spaceship sequence", "Seeded starfield, procedural planet with atmosphere, ship flyby. Three.js."),
    "B10": ("Premium smartphone advertisement", "Phone emerges from darkness, headline mask reveal, CTA pop."),
    "B11": ("Multi-track footage-editing demo", "Three clips, crossfades, graded looks, titles, burned-in captions, mixed audio."),
    "B12": ("Animated infographic", "Donut chart draw, legend, counter cards, source note. Illustrative data."),
}


def latest_run() -> Path | None:
    runs = sorted(RESULTS.glob("run-*.json"))
    return runs[-1] if runs else None


def main() -> int:
    run_path = latest_run()
    if not run_path:
        print("[showcase] ERROR: no benchmark run found; run benchmarks/videos/render_videos.py first",
              file=sys.stderr)
        return 1
    run = json.loads(run_path.read_text(encoding="utf-8"))
    items = []
    for r in run.get("results", []):
        if r.get("status") != "ok":
            continue
        bid = r["id"]
        title, desc = DESCRIPTIONS.get(bid, (r.get("name", bid), ""))
        video = ROOT / r["output"]
        preview = RESULTS / "previews" / f"{bid}-sheet.jpg"
        meta_path = RESULTS / "output" / f"{bid}.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
        verification = meta.get("verification") or {}
        settings = meta.get("settings") or {}
        # scene renders expose probe under result.probe; timeline renders under verification
        probe = (meta.get("result") or {}).get("probe") or meta.get("probe") or {}
        pv = probe.get("video") or verification.get("video") or {}
        fps_raw = pv.get("fps")
        if isinstance(fps_raw, str) and "/" in fps_raw:
            num, den = fps_raw.split("/", 1)
            fps_raw = round(float(num) / float(den), 2) if float(den) else None
        items.append({
            "id": bid,
            "title": title,
            "description": desc,
            "engine": r.get("engine"),
            "video": os.path.relpath(video, HERE).replace("\\", "/"),
            "preview": os.path.relpath(preview, HERE).replace("\\", "/") if preview.is_file() else None,
            "bytes": r.get("bytes"),
            "wall_s": r.get("wall_s"),
            "render_s": r.get("render_s"),
            "encode_s": r.get("encode_s"),
            "frames": r.get("frames"),
            "width": pv.get("width") or settings.get("width"),
            "height": pv.get("height") or settings.get("height"),
            "fps": fps_raw or settings.get("fps"),
            "duration": probe.get("duration") or verification.get("duration"),
            "codec": pv.get("codec") or settings.get("vcodec"),
            "verified": verification.get("ok") if verification else bool(probe),
        })
    manifest = {
        "generated_from": str(run_path.relative_to(ROOT)).replace("\\", "/"),
        "timestamp": run.get("timestamp"),
        "machine": run.get("machine"),
        "mode": run.get("mode"),
        "summary": run.get("summary"),
        "items": items,
    }
    out = HERE / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    # manifest.js lets index.html work from file:// (fetch is blocked on file URLs)
    js = HERE / "manifest.js"
    js.write_text("window.C2V_SHOWCASE = " + json.dumps(manifest, indent=2) + ";\n", encoding="utf-8")
    print(f"[showcase] manifest -> {out} ({len(items)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
