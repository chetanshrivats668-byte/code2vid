#!/usr/bin/env python
"""Run the code2vid benchmark harness.

For every task in tasks.json that has a reference scene, this renders the scene, runs the
automated QA, and records objective metrics (time, size, frames, QA findings, determinism).

Usage:
  python benchmarks/run_benchmark.py                 # all tasks with a scene
  python benchmarks/run_benchmark.py --task T01 T05  # selected tasks
  python benchmarks/run_benchmark.py --mode fast     # faster pass
  python benchmarks/run_benchmark.py --out benchmarks/results/run.json

It never invents numbers: every value comes from the renderer's metadata or qa_check's JSON.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RENDER = ROOT / "scripts" / "render_html.py"
QA = ROOT / "scripts" / "qa_check.py"
TASKS = Path(__file__).resolve().parent / "tasks.json"


def run(cmd: list[str], timeout: int = 1800) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def run_task(task: dict, out_dir: Path, mode: str | None, crf: int | None) -> dict:
    scene_rel = task.get("scene")
    if not scene_rel:
        return {"id": task["id"], "status": "no-scene", "category": task["category"]}
    scene = ROOT / scene_rel
    if not scene.is_file():
        return {"id": task["id"], "status": "no-scene", "category": task["category"]}

    w, h = task["canvas"]
    is_video = task["deliverable"] == "video"
    ext = ".mp4" if is_video else ".jpg"
    out = out_dir / f"{task['id']}{ext}"
    meta_path = out_dir / f"{task['id']}.json"

    cmd = [sys.executable, str(RENDER), "--html", str(scene), "--out", str(out),
           "--width", str(w), "--height", str(h), "--metadata", str(meta_path), "--quiet"]
    if is_video:
        cmd += ["--fps", str(task.get("fps", 30)), "--duration", str(task["duration"])]
        if crf is not None:
            cmd += ["--crf", str(crf)]
    else:
        cmd += ["--scale", "2"]
    if mode:
        cmd += ["--mode", mode]

    t0 = time.time()
    proc = run(cmd)
    wall = round(time.time() - t0, 2)

    result: dict = {
        "id": task["id"],
        "category": task["category"],
        "deliverable": task["deliverable"],
        "canvas": task["canvas"],
        "status": "ok" if proc.returncode == 0 else "render-failed",
        "wall_s": wall,
    }
    if proc.returncode != 0:
        result["error"] = (proc.stderr or proc.stdout).strip()[-500:]
        return result

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    res = meta.get("result", {})
    result.update({
        "render_s": res.get("render_s"),
        "encode_s": res.get("encode_s"),
        "frames": res.get("frames"),
        "workers": res.get("workers"),
        "bytes": meta.get("output", {}).get("bytes"),
        "page_errors": len(meta.get("errors", [])),
        "probe": res.get("probe"),
    })

    qa_cmd = [sys.executable, str(QA), "--html", str(scene), "--width", str(w), "--height", str(h),
              "--out", str(out), "--json", "--quiet"]
    if is_video:
        qa_cmd += ["--duration", str(task["duration"]), "--fps", str(task.get("fps", 30))]
    qa_proc = run(qa_cmd)
    try:
        qa = json.loads(qa_proc.stdout)
        result["qa"] = {
            "ok": qa.get("ok"),
            "P0": qa["summary"]["P0"], "P1": qa["summary"]["P1"], "P2": qa["summary"]["P2"],
            "codes": sorted({i["code"] for i in qa.get("issues", [])}),
        }
    except Exception as exc:  # pragma: no cover
        result["qa"] = {"ok": None, "error": str(exc)}
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="code2vid benchmark harness")
    ap.add_argument("--task", nargs="*", help="task ids to run (default: all with a scene)")
    ap.add_argument("--mode", default=None, help="quality mode passed to the renderer")
    ap.add_argument("--crf", type=int, default=None, help="override CRF for video tasks")
    ap.add_argument("--out", default=None, help="write the results JSON here")
    ap.add_argument("--out-dir", default=None, help="directory for rendered outputs")
    args = ap.parse_args(argv)

    data = json.loads(TASKS.read_text(encoding="utf-8"))
    tasks = data["tasks"]
    if args.task:
        wanted = {t.upper() for t in args.task}
        tasks = [t for t in tasks if t["id"].upper() in wanted]

    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else (
        Path(__file__).resolve().parent / "results" / "output")
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for task in tasks:
        print(f"[bench] {task['id']} {task['category']} ...", flush=True)
        r = run_task(task, out_dir, args.mode, args.crf)
        results.append(r)
        if r["status"] == "ok":
            qa = r.get("qa", {})
            print(f"[bench]   ok  render={r.get('render_s')}s encode={r.get('encode_s')}s "
                  f"bytes={r.get('bytes')} qa=P0:{qa.get('P0')}/P1:{qa.get('P1')}", flush=True)
        else:
            print(f"[bench]   {r['status']}", flush=True)

    ran = [r for r in results if r["status"] == "ok"]
    summary = {
        "tasks_total": len(tasks),
        "tasks_run": len(ran),
        "tasks_failed": sum(1 for r in results if r["status"] == "render-failed"),
        "tasks_no_scene": sum(1 for r in results if r["status"] == "no-scene"),
        "qa_clean": sum(1 for r in ran
                        if r.get("qa", {}).get("P0") == 0 and r.get("qa", {}).get("P1") == 0),
        "qa_p0": sum(1 for r in ran if (r.get("qa", {}).get("P0") or 0) > 0),
        "total_render_s": round(sum(r.get("render_s") or 0 for r in ran), 1),
        "total_encode_s": round(sum(r.get("encode_s") or 0 for r in ran), 1),
        "total_bytes": sum(r.get("bytes") or 0 for r in ran),
    }

    payload = {
        "tool": "code2vid",
        "version": "2.0.0",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "machine": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "cpu_count": os.cpu_count(),
        },
        "mode": args.mode or "default",
        "summary": summary,
        "results": results,
    }

    out = Path(args.out).expanduser().resolve() if args.out else (
        Path(__file__).resolve().parent / "results" / f"run-{time.strftime('%Y%m%d-%H%M%S')}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("\n[bench] summary")
    for k, v in summary.items():
        print(f"[bench]   {k}: {v}")
    print(f"[bench] results -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
