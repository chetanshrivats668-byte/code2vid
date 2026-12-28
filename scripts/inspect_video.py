#!/usr/bin/env python
"""code2vid video inspection: QA a rendered or edited video file.

  inspect_video.py --input final.mp4 [--out report.json] [--contact-sheet sheet.jpg]
      [--key-frames DIR] [--key-times "0,1.5,3"] [--closeups DIR] [--json] [--strict]

Checks: black segments, frozen segments, loudness/peak, luma flicker, duplicate
frames, missing audio. Writes a contact sheet, key frames and 2x centre close-up
crops for visual inspection. Exit 1 on a P0 issue (or P1 with --strict).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="inspect_video.py",
        description="Inspect a rendered/edited video for technical and temporal issues.",
    )
    p.add_argument("--input", required=True, help="Video file to inspect.")
    p.add_argument("--out", default=None, help="JSON report path.")
    p.add_argument("--contact-sheet", default=None, help="Contact sheet output path.")
    p.add_argument("--key-frames", default=None, help="Directory for key frame PNGs.")
    p.add_argument("--key-times", default=None, help="Comma-separated key frame times (s).")
    p.add_argument("--closeups", default=None, help="Directory for 2x centre close-up crops.")
    p.add_argument("--samples", type=int, default=8, help="Contact sheet samples (default 8).")
    p.add_argument("--json", action="store_true", help="Print the report as JSON.")
    p.add_argument("--strict", action="store_true", help="Treat P1 issues as failures.")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    p.add_argument("--ffprobe", default="ffprobe", help="ffprobe executable or path.")
    return p.parse_args(argv)


def inspect(path: Path, args: argparse.Namespace) -> dict:
    import media_analyze as ma
    probe = ma.ffprobe_json(path, args.ffprobe)
    facts = ma.stream_facts(probe)
    duration = facts["duration"]
    issues: list[dict] = []

    def add(level: str, code: str, message: str) -> None:
        issues.append({"level": level, "code": code, "message": message})

    black = ma.detect_black(path, args.ffmpeg)
    freeze = ma.detect_freeze(path, args.ffmpeg)
    diff = ma.frame_diff_series(path, args.ffmpeg)
    loud = ma.loudness(path, args.ffmpeg) if facts["audio"] else None

    if not facts["video"]:
        add("P0", "E_NO_VIDEO", "no video stream")
    if not facts["audio"]:
        add("P2", "I_NO_AUDIO", "no audio stream (fine for silent pieces)")
    for seg in black:
        if seg["duration"] >= 0.3:
            add("P1", "W_BLACK", f"black segment {seg['start']:.2f}s-{seg['end']:.2f}s "
                f"({seg['duration']:.2f}s)")
    for seg in freeze:
        add("P1", "W_FREEZE", f"frozen segment from {seg['start']:.2f}s "
            f"({seg.get('duration') or '?'}s)")
    if diff:
        if diff["duplicate_frames_pct"] > 25:
            add("P1", "W_DUPLICATE_FRAMES",
                f"{diff['duplicate_frames_pct']}% near-duplicate frames")
        if diff["luma_flicker_index"] > 1.5:
            add("P1", "W_FLICKER", f"luma flicker index {diff['luma_flicker_index']}")
    if loud:
        lufs = loud.get("integrated_lufs")
        peak = loud.get("true_peak_dbtp")
        if lufs is not None and lufs > -10:
            add("P1", "W_LOUD", f"{lufs} LUFS is hot")
        if lufs is not None and lufs < -30:
            add("P1", "W_QUIET", f"{lufs} LUFS is very quiet")
        if peak is not None and peak > -0.5:
            add("P1", "W_PEAK", f"true peak {peak} dBTP risks clipping")

    artifacts: dict = {}
    if args.contact_sheet:
        sheet = Path(args.contact_sheet).expanduser()
        labels = ma.make_contact_sheet(path, duration, sheet, args.ffmpeg, samples=args.samples)
        if labels:
            artifacts["contact_sheet"] = str(sheet.resolve())
    times = [0.0, duration * 0.25, duration * 0.5, duration * 0.75, max(0.0, duration - 0.05)]
    if args.key_times:
        try:
            times = [float(x) for x in args.key_times.split(",") if x.strip()]
        except ValueError:
            add("P2", "W_KEY_TIMES", "--key-times could not be parsed; using defaults")
    if args.key_frames:
        kdir = Path(args.key_frames).expanduser()
        kdir.mkdir(parents=True, exist_ok=True)
        saved = []
        for t in times:
            img = ma.extract_frame(path, min(t, max(0.0, duration - 0.01)), args.ffmpeg)
            if img is None:
                continue
            kp = kdir / f"key-{t:06.2f}s.png"
            img.save(kp)
            saved.append(str(kp.resolve()))
        artifacts["key_frames"] = saved
    if args.closeups:
        cdir = Path(args.closeups).expanduser()
        cdir.mkdir(parents=True, exist_ok=True)
        saved = []
        for t in times:
            img = ma.extract_frame(path, min(t, max(0.0, duration - 0.01)), args.ffmpeg)
            if img is None:
                continue
            w, h = img.size
            cw, ch = max(1, w // 4), max(1, h // 4)
            crop = img.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))
            crop = crop.resize((cw * 2, ch * 2))
            cp = cdir / f"closeup-{t:06.2f}s.png"
            crop.save(cp)
            saved.append(str(cp.resolve()))
        artifacts["closeups"] = saved

    return {
        "input": str(path),
        "facts": facts,
        "analysis": {"black_segments": black, "freeze_segments": freeze,
                     "frame_diff": diff, "loudness": loud},
        "issues": issues,
        "artifacts": artifacts,
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    path = Path(args.input).expanduser().resolve()
    if not path.is_file():
        print(f"[code2vid] ERROR: input not found: {path}", file=sys.stderr)
        return 2
    try:
        report = inspect(path, args)
    except (OSError, RuntimeError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    out = Path(args.out).expanduser() if args.out else path.with_suffix(path.suffix + ".inspect.json")
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    p0 = [i for i in report["issues"] if i["level"] == "P0"]
    p1 = [i for i in report["issues"] if i["level"] == "P1"]
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"[code2vid] inspection -> {out.resolve()}")
        for issue in report["issues"]:
            print(f"  [{issue['level']}] {issue['code']}: {issue['message']}")
        if not report["issues"]:
            print("  no technical issues detected")
    failed = bool(p0) or (args.strict and bool(p1))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())


