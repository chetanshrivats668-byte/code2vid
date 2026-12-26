#!/usr/bin/env python
"""Detect musical onset/beat candidates and write a scene-friendly timing map."""
from __future__ import annotations

import argparse
import array
import json
import math
import shutil
import statistics
import subprocess
import sys
from pathlib import Path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Analyze local audio and write editable onset markers for motion sync."
    )
    p.add_argument("--audio", required=True, help="Local music/audio file supported by FFmpeg.")
    p.add_argument("--out", default="music-sync.json", help="JSON timing map output path.")
    p.add_argument("--sample-rate", type=int, default=11025,
                   help="Mono analysis sample rate (8000-48000; default: 11025).")
    p.add_argument("--window-ms", type=int, default=20,
                   help="RMS analysis window in milliseconds (10-100; default: 20).")
    p.add_argument("--sensitivity", type=float, default=1.8,
                   help="Transient threshold in robust deviations (0.5-6; default: 1.8).")
    p.add_argument("--min-gap", type=float, default=0.22,
                   help="Minimum seconds between onset candidates (default: 0.22).")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    return p.parse_args(argv)


def resolve_tool(name: str) -> str | None:
    return shutil.which(name) or (name if Path(name).is_file() else None)


def audio_pcm(path: Path, ffmpeg: str, rate: int) -> bytes:
    exe = resolve_tool(ffmpeg)
    if not exe:
        raise RuntimeError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    result = subprocess.run(
        [exe, "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(rate),
         "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1"],
        capture_output=True, check=False,
    )
    if result.returncode or not result.stdout:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"FFmpeg could not decode {path.name}: {detail or 'no audio samples'}")
    return result.stdout


def rms_envelope(raw: bytes, rate: int, window_ms: int) -> list[float]:
    samples = array.array("h")
    samples.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if sys.byteorder != "little":
        samples.byteswap()
    width = max(1, rate * window_ms // 1000)
    envelope = []
    for start in range(0, len(samples) - width + 1, width):
        block = samples[start:start + width]
        envelope.append(math.sqrt(sum(x * x for x in block) / len(block)) / 32768)
    return envelope


def detect_onsets(envelope: list[float], rate: int, window_ms: int,
                  sensitivity: float, min_gap: float) -> list[float]:
    if len(envelope) < 3:
        return []
    flux = [0.0] + [max(0.0, envelope[i] - envelope[i - 1]) for i in range(1, len(envelope))]
    baseline = statistics.median(flux)
    deviations = [abs(x - baseline) for x in flux]
    mad = statistics.median(deviations)
    threshold = baseline + sensitivity * max(mad, 1e-5)
    step = window_ms / 1000
    candidates = [i for i in range(1, len(flux) - 1)
                  if flux[i] >= threshold and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]]
    selected: list[int] = []
    for idx in candidates:
        if not selected or (idx - selected[-1]) * step >= min_gap:
            selected.append(idx)
        elif flux[idx] > flux[selected[-1]]:
            selected[-1] = idx
    return [round(i * step, 3) for i in selected]


def estimate_bpm(onsets: list[float]) -> float | None:
    intervals = [b - a for a, b in zip(onsets, onsets[1:]) if 0.3 <= b - a <= 1.0]
    if len(intervals) < 3:
        return None
    bpm = 60 / statistics.median(intervals)
    while bpm < 60:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    return round(bpm, 1)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    audio = Path(args.audio).expanduser().resolve()
    out = Path(args.out).expanduser()
    if not audio.is_file():
        print(f"[code2vid] ERROR: audio file not found: {audio}", file=sys.stderr)
        return 2
    if out.resolve() == audio:
        print("[code2vid] ERROR: output path must differ from the audio input", file=sys.stderr)
        return 2
    if not 8000 <= args.sample_rate <= 48000 or not 10 <= args.window_ms <= 100:
        print("[code2vid] ERROR: sample rate or analysis window is out of range", file=sys.stderr)
        return 2
    if not 0.5 <= args.sensitivity <= 6 or not 0.08 <= args.min_gap <= 1.5:
        print("[code2vid] ERROR: sensitivity or minimum gap is out of range", file=sys.stderr)
        return 2
    try:
        raw = audio_pcm(audio, args.ffmpeg, args.sample_rate)
        envelope = rms_envelope(raw, args.sample_rate, args.window_ms)
        onsets = detect_onsets(envelope, args.sample_rate, args.window_ms,
                               args.sensitivity, args.min_gap)
        duration = round(len(envelope) * args.window_ms / 1000, 3)
        payload = {
            "audio": str(audio),
            "duration_seconds": duration,
            "analysis": {"sample_rate_hz": args.sample_rate, "window_ms": args.window_ms,
                         "sensitivity": args.sensitivity, "min_gap_seconds": args.min_gap},
            "estimated_bpm": estimate_bpm(onsets),
            "onsets_seconds": onsets,
            "note": "Onsets are editable candidates; review against the track before using as beats.",
        }
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    except (OSError, RuntimeError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"[code2vid] music map -> {out.resolve()} ({len(onsets)} onset candidate(s), "
          f"BPM {payload['estimated_bpm'] or 'unknown'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
