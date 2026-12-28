#!/usr/bin/env python
"""code2vid audio tools: loudness checks, waveform preview and mixing chain recipes.

  audio_tools.py analyze --input track.wav [--out report.json] [--waveform wave.png]
  audio_tools.py loudness --input final.mp4 --target -14
  audio_tools.py chain --preset voice|music|podcast|broadcast

Loudness targets are common delivery values; verify current platform guidance
before publishing (see knowledge/21-audio-mixing.md for sources).
"""
from __future__ import annotations

import argparse
import array
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

# Integrated loudness targets (LUFS) commonly used for delivery.
TARGETS = {
    "youtube": {"lufs": -14.0, "tp": -1.0, "note": "YouTube normalizes loud uploads toward about -14 LUFS"},
    "spotify": {"lufs": -14.0, "tp": -1.0, "note": "Spotify normalizes toward about -14 LUFS"},
    "apple-music": {"lufs": -16.0, "tp": -1.0, "note": "Apple Music sound check targets about -16 LUFS"},
    "podcast": {"lufs": -16.0, "tp": -1.0, "note": "common podcast target (Apple Podcasts guidance)"},
    "broadcast-ebu": {"lufs": -23.0, "tp": -1.0, "note": "EBU R128 broadcast"},
    "social": {"lufs": -14.0, "tp": -1.0, "note": "common short-form target; platforms do not publish exact values"},
}

# Ready-to-use ffmpeg filter chains (documented in knowledge/21-audio-mixing.md).
CHAINS = {
    "voice": ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1.2:g=3,"
              "acompressor=threshold=-18dB:ratio=3:attack=10:release=120:makeup=2,"
              "alimiter=limit=0.89"),
    "music": "equalizer=f=60:t=q:w=1:g=1.5,equalizer=f=12000:t=q:w=1:g=-1,alimiter=limit=0.89",
    "podcast": ("highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=150:makeup=2,"
                "loudnorm=I=-16:TP=-1.0:LRA=11"),
    "broadcast": "loudnorm=I=-23:TP=-1.0:LRA=7",
    "ducking": "[0:a][1:a]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[ducked]",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="audio_tools.py",
        description="Loudness analysis, waveform preview and mixing chain recipes.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    pa = sub.add_parser("analyze", help="Loudness, silence and peak analysis.")
    pa.add_argument("--input", required=True)
    pa.add_argument("--out", default=None)
    pa.add_argument("--waveform", default=None, help="Write a waveform PNG.")
    pl = sub.add_parser("loudness", help="Check loudness against a target.")
    pl.add_argument("--input", required=True)
    pl.add_argument("--target", type=float, default=-14.0, help="Target LUFS (default -14).")
    pl.add_argument("--tolerance", type=float, default=1.5, help="Allowed LU deviation (default 1.5).")
    pc = sub.add_parser("chain", help="Print a recommended ffmpeg filter chain.")
    pc.add_argument("--preset", choices=sorted(CHAINS), required=True)
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    return p.parse_args(argv)


def resolve_tool(name: str) -> str | None:
    return shutil.which(name) or (name if Path(name).is_file() else None)


def peak_levels(path: Path, ffmpeg: str) -> dict | None:
    """volumedetect mean/max volume in dB."""
    exe = resolve_tool(ffmpeg)
    if not exe:
        return None
    result = subprocess.run(
        [exe, "-hide_banner", "-nostats", "-i", str(path), "-vn",
         "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, check=False)
    text = result.stderr.decode("utf-8", errors="replace")
    out: dict = {}
    for key, label in (("mean_volume", "mean_db"), ("max_volume", "max_db")):
        for line in text.splitlines():
            if f"{key}:" in line:
                try:
                    out[label] = float(line.split(f"{key}:")[1].split("dB")[0].strip())
                except (IndexError, ValueError):
                    pass
    return out or None


def waveform_png(path: Path, out: Path, ffmpeg: str, width: int = 900, height: int = 180) -> bool:
    """Draw a peak-envelope waveform preview."""
    from PIL import Image, ImageDraw
    exe = resolve_tool(ffmpeg)
    if not exe:
        return False
    rate = 8000
    result = subprocess.run(
        [exe, "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(rate),
         "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1"],
        capture_output=True, check=False)
    raw = result.stdout
    if result.returncode or not raw:
        return False
    samples = array.array("h")
    samples.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        return False
    bucket = max(1, len(samples) // width)
    img = Image.new("RGB", (width, height), (16, 19, 25))
    draw = ImageDraw.Draw(img)
    mid = height // 2
    for x in range(width):
        chunk = samples[x * bucket:(x + 1) * bucket]
        if not chunk:
            break
        peak = max(abs(min(chunk)), abs(max(chunk))) / 32768
        amp = int(peak * (mid - 6))
        draw.line([(x, mid - amp), (x, mid + amp)], fill=(120, 220, 160))
    draw.line([(0, mid), (width, mid)], fill=(60, 70, 85))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return True


def analyze(path: Path, ffmpeg: str) -> dict:
    import media_analyze as ma
    report: dict = {"input": str(path)}
    report["loudness"] = ma.loudness(path, ffmpeg)
    report["peaks"] = peak_levels(path, ffmpeg)
    report["silence_segments"] = ma.detect_silence(path, ffmpeg)
    issues = []
    loud = report["loudness"] or {}
    lufs = loud.get("integrated_lufs")
    peak = loud.get("true_peak_dbtp")
    if lufs is not None and lufs > -10:
        issues.append({"level": "warning", "code": "W_LOUD",
                       "message": f"{lufs} LUFS is hot; target -14 (web) or -16 (podcast)"})
    if lufs is not None and lufs < -30:
        issues.append({"level": "warning", "code": "W_QUIET",
                       "message": f"{lufs} LUFS is very quiet; normalize with loudnorm"})
    if peak is not None and peak > -0.5:
        issues.append({"level": "warning", "code": "W_PEAK",
                       "message": f"true peak {peak} dBTP risks clipping; limit to <= -1 dBTP"})
    max_db = (report["peaks"] or {}).get("max_db")
    if max_db is not None and max_db > -0.1:
        issues.append({"level": "warning", "code": "W_CLIP",
                       "message": f"sample peak {max_db} dB is at full scale; clipping likely"})
    report["issues"] = issues
    return report


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "chain":
            print(CHAINS[args.preset])
            return 0
        path = Path(args.input).expanduser().resolve()
        if not path.is_file():
            print(f"[code2vid] ERROR: input not found: {path}", file=sys.stderr)
            return 2
        if args.command == "loudness":
            import media_analyze as ma
            loud = ma.loudness(path, args.ffmpeg)
            if not loud or loud.get("integrated_lufs") is None:
                print("[code2vid] ERROR: no audio stream or loudness could not be measured",
                      file=sys.stderr)
                return 1
            lufs = loud["integrated_lufs"]
            delta = lufs - args.target
            ok = abs(delta) <= args.tolerance
            print(f"[code2vid] loudness: {lufs} LUFS (target {args.target}, "
                  f"delta {delta:+.1f} LU), true peak {loud.get('true_peak_dbtp')} dBTP -> "
                  f"{'OK' if ok else 'OUT OF RANGE'}")
            return 0 if ok else 1
        if args.command == "analyze":
            report = analyze(path, args.ffmpeg)
            if args.waveform:
                report["waveform"] = str(Path(args.waveform).expanduser().resolve()) \
                    if waveform_png(path, Path(args.waveform).expanduser(), args.ffmpeg) else None
            out = Path(args.out).expanduser() if args.out else path.with_suffix(path.suffix + ".audio.json")
            out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            loud = report["loudness"] or {}
            print(f"[code2vid] audio analysis -> {out.resolve()}")
            print(f"  loudness: {loud.get('integrated_lufs')} LUFS, "
                  f"peak {loud.get('true_peak_dbtp')} dBTP, LRA {loud.get('lra_lu')} LU")
            for issue in report["issues"]:
                print(f"  [{issue['level'].upper()}] {issue['code']}: {issue['message']}")
            return 0
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


