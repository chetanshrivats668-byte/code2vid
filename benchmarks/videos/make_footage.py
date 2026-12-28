#!/usr/bin/env python
"""Generate original procedural footage and audio for the benchmark videos.

Everything is synthesized locally with ffmpeg lavfi sources and Python (wave):
no external media, no licensing questions, fully reproducible.

  python benchmarks/videos/make_footage.py [--out benchmarks/videos/assets]
"""
from __future__ import annotations

import argparse
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(cmd: list[str]) -> None:
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(f"ffmpeg failed: {result.stderr[-400:]}")


def make_video(out: Path, lavfi: str, duration: float, fps: int = 30,
               size: str = "1920x1080", extra: list[str] | None = None) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
           f"{lavfi}=size={size}:rate={fps}"]
    if extra:
        cmd += extra
    cmd += ["-t", str(duration), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-pix_fmt", "yuv420p", str(out)]
    run(cmd)


def make_beat_wav(out: Path, bpm: float = 120.0, duration: float = 12.0,
                  sample_rate: int = 48000) -> None:
    """Synthesize a 120 BPM kick + hat pattern (original, deterministic)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    beat = 60.0 / bpm
    n = int(duration * sample_rate)
    samples = [0.0] * n
    for i in range(n):
        t = i / sample_rate
        phase = (t % beat) / beat
        # kick: decaying 55 Hz sine on every beat
        kick = math.sin(2 * math.pi * 55 * t) * math.exp(-phase * 9) * 0.55
        # hat: short noise burst on the off-beat
        off = ((t + beat / 2) % beat) / beat
        hat = 0.0
        if off < 0.06:
            hat = (math.sin(2 * math.pi * 9000 * t) * 0.5 + math.sin(2 * math.pi * 12000 * t) * 0.5) \
                  * math.exp(-off * 60) * 0.18
        # bass pulse on the beat
        bass = math.sin(2 * math.pi * 110 * t) * math.exp(-phase * 4) * 0.22
        samples[i] = max(-1.0, min(1.0, kick + hat + bass))
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))


def make_pad_wav(out: Path, duration: float = 12.0, sample_rate: int = 48000) -> None:
    """Synthesize a soft two-note pad (original, deterministic)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    n = int(duration * sample_rate)
    samples = [0.0] * n
    for i in range(n):
        t = i / sample_rate
        env = min(1.0, t / 1.5) * min(1.0, (duration - t) / 1.5)
        a = math.sin(2 * math.pi * 220 * t) * 0.16
        b = math.sin(2 * math.pi * 330 * t) * 0.10
        c = math.sin(2 * math.pi * 440 * t) * 0.06
        samples[i] = max(-1.0, min(1.0, (a + b + c) * env))
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate procedural benchmark footage/audio.")
    ap.add_argument("--out", default=str(HERE / "assets"))
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    footage = out / "footage"
    audio = out / "audio"
    print("[bench] generating procedural footage ...")
    make_video(footage / "doc-a.mp4", "gradients", 6.0,
               extra=["-vf", "hue=h=200:s=0.7,eq=brightness=-0.04:contrast=1.05"])
    make_video(footage / "doc-b.mp4", "mandelbrot", 6.0,
               extra=["-vf", "hue=h=30:s=0.8"])
    make_video(footage / "doc-c.mp4", "life", 6.0,
               extra=["-vf", "hue=h=120:s=0.6,eq=contrast=1.1"])
    make_video(footage / "game-a.mp4", "testsrc2", 4.0,
               extra=["-vf", "hue=h=280:s=1.2"])
    make_video(footage / "game-b.mp4", "testsrc2", 4.0,
               extra=["-vf", "hue=h=140:s=1.2"])
    make_video(footage / "game-c.mp4", "testsrc2", 4.0,
               extra=["-vf", "hue=h=20:s=1.2"])
    print("[bench] generating audio ...")
    make_beat_wav(audio / "beat-120.wav")
    make_pad_wav(audio / "pad.wav")
    print(f"[bench] assets -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
