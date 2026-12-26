#!/usr/bin/env python
"""Build a visual contact sheet from user-provided image and video references."""
from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

VIDEO_SUFFIXES = {".avi", ".m4v", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm", ".wmv"}
CELL_W = 420
IMAGE_H = 236
LABEL_H = 42
GAP = 16
MARGIN = 24
BG = (18, 21, 28)
INK = (238, 241, 246)
MUTED = (165, 174, 188)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Create a contact sheet from local image and video references."
    )
    p.add_argument("--reference", action="append", required=True,
                   help="Local image or video path; repeat for multiple references.")
    p.add_argument("--out", default="reference-sheet.jpg",
                   help="Output contact sheet (.jpg or .png; default: reference-sheet.jpg).")
    p.add_argument("--frames-per-video", type=int, default=6,
                   help="Evenly sampled frames per video (1-24; default: 6).")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    p.add_argument("--ffprobe", default="ffprobe", help="ffprobe executable or path.")
    return p.parse_args(argv)


def video_duration(path: Path, ffprobe: str) -> float:
    exe = shutil.which(ffprobe) or (ffprobe if Path(ffprobe).is_file() else None)
    if not exe:
        raise RuntimeError("ffprobe was not found; install FFmpeg or pass --ffprobe.")
    result = subprocess.run(
        [exe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode:
        raise RuntimeError(f"ffprobe could not read {path.name}: {result.stderr.strip()}")
    try:
        duration = float(result.stdout.strip())
    except ValueError as exc:
        raise RuntimeError(f"No usable video duration found for {path.name}.") from exc
    if duration <= 0:
        raise RuntimeError(f"Video duration is not positive for {path.name}.")
    return duration


def extract_frame(path: Path, seconds: float, ffmpeg: str) -> Image.Image:
    exe = shutil.which(ffmpeg) or (ffmpeg if Path(ffmpeg).is_file() else None)
    if not exe:
        raise RuntimeError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    result = subprocess.run(
        [exe, "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(path),
         "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
        capture_output=True, check=False,
    )
    if result.returncode or not result.stdout:
        raise RuntimeError(f"Could not extract frame at {seconds:.2f}s from {path.name}.")
    with Image.open(io.BytesIO(result.stdout)) as frame:
        return ImageOps.exif_transpose(frame).convert("RGB")


def load_references(args: argparse.Namespace) -> list[tuple[Image.Image, str]]:
    items: list[tuple[Image.Image, str]] = []
    for raw_path in args.reference:
        path = Path(raw_path).expanduser().resolve()
        if not path.is_file():
            raise RuntimeError(f"Reference file does not exist: {path}")
        if path.suffix.lower() not in VIDEO_SUFFIXES:
            try:
                with Image.open(path) as source:
                    items.append((ImageOps.exif_transpose(source).convert("RGB"), path.name))
                continue
            except (OSError, ValueError):
                pass
        duration = video_duration(path, args.ffprobe)
        for i in range(args.frames_per_video):
            t = duration * (i + 0.5) / args.frames_per_video
            items.append((extract_frame(path, t, args.ffmpeg), f"{path.name} · {t:.2f}s"))
    return items


def fit(image: Image.Image, width: int, height: int) -> Image.Image:
    thumb = ImageOps.contain(image, (width, height), method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (width, height), (8, 10, 14))
    canvas.paste(thumb, ((width - thumb.width) // 2, (height - thumb.height) // 2))
    return canvas


def make_sheet(items: list[tuple[Image.Image, str]], out: Path) -> None:
    columns = min(3, max(1, len(items)))
    rows = (len(items) + columns - 1) // columns
    cell_h = IMAGE_H + LABEL_H
    sheet = Image.new("RGB", (MARGIN * 2 + columns * CELL_W + (columns - 1) * GAP,
                               MARGIN * 2 + rows * cell_h + (rows - 1) * GAP), BG)
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("segoeui.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for i, (image, label) in enumerate(items):
        x = MARGIN + (i % columns) * (CELL_W + GAP)
        y = MARGIN + (i // columns) * (cell_h + GAP)
        sheet.paste(fit(image, CELL_W, IMAGE_H), (x, y))
        draw.text((x + 4, y + IMAGE_H + 8), label, fill=INK, font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in {".jpg", ".jpeg"}:
        sheet.save(out, quality=90, optimize=True)
    else:
        sheet.save(out, optimize=True)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out = Path(args.out).expanduser()
    if out.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        print("[code2vid] ERROR: --out must end in .jpg, .jpeg, or .png", file=sys.stderr)
        return 2
    if not 1 <= args.frames_per_video <= 24:
        print("[code2vid] ERROR: --frames-per-video must be between 1 and 24", file=sys.stderr)
        return 2
    out_abs = out.resolve()
    if any(Path(raw).expanduser().resolve() == out_abs for raw in args.reference):
        print("[code2vid] ERROR: output path must be different from every reference path", file=sys.stderr)
        return 2
    try:
        items = load_references(args)
        make_sheet(items, out)
    except (OSError, RuntimeError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"[code2vid] reference sheet -> {out.resolve()} ({len(items)} frame(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
