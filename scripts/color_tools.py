#!/usr/bin/env python
"""code2vid colour tools: objective colour analysis and shot matching.

  color_tools.py analyze --input clip.mp4 [--samples 8] [--out report.json] [--charts DIR]
  color_tools.py charts --input frame.png --out DIR
  color_tools.py match --input a.mp4 --input b.mp4 [--out match.json]

Charts written by `charts`/`analyze --charts`:
  histogram.png   luma + R/G/B histograms
  waveform.png    luma waveform (column-wise luma distribution)
  parade.png      RGB parade (three waveforms side by side)
  vectorscope.png chroma scatter (Cb/Cr)

`match` computes per-input luma/contrast/saturation/channel-balance statistics,
picks the median as the target look and prints an ffmpeg `eq`/`colorbalance`
filter chain per input to bring each shot toward the target. Suggestions are
starting points: verify with charts after applying.
"""
from __future__ import annotations

import argparse
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="color_tools.py",
        description="Objective colour analysis, charts and shot-matching suggestions.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    pa = sub.add_parser("analyze", help="Analyze sampled frames of a video/image.")
    pa.add_argument("--input", required=True)
    pa.add_argument("--samples", type=int, default=8)
    pa.add_argument("--out", default=None, help="JSON report path.")
    pa.add_argument("--charts", default=None, help="Directory for chart PNGs (first sample).")
    pc = sub.add_parser("charts", help="Write charts for a single image.")
    pc.add_argument("--input", required=True)
    pc.add_argument("--out", required=True, help="Output directory.")
    pm = sub.add_parser("match", help="Suggest eq/colorbalance chains to match shots.")
    pm.add_argument("--input", action="append", required=True, help="Repeat for each shot.")
    pm.add_argument("--samples", type=int, default=6)
    pm.add_argument("--out", default=None, help="JSON report path.")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    return p.parse_args(argv)


def resolve_tool(name: str) -> str | None:
    return shutil.which(name) or (name if Path(name).is_file() else None)


def load_image(path: Path, ffmpeg: str):
    """Load an image file or extract the first frame of a video."""
    from PIL import Image, ImageOps
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}:
        with Image.open(path) as img:
            return ImageOps.exif_transpose(img).convert("RGB")
    exe = resolve_tool(ffmpeg)
    if not exe:
        raise RuntimeError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    result = subprocess.run(
        [exe, "-v", "error", "-i", str(path), "-frames:v", "1",
         "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
        capture_output=True, check=False)
    if result.returncode or not result.stdout:
        raise RuntimeError(f"could not extract a frame from {path.name}")
    with Image.open(io.BytesIO(result.stdout)) as img:
        return img.convert("RGB")


def extract_frame_at(path: Path, seconds: float, ffmpeg: str):
    from PIL import Image
    exe = resolve_tool(ffmpeg)
    if not exe:
        raise RuntimeError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    result = subprocess.run(
        [exe, "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(path), "-frames:v", "1",
         "-f", "image2pipe", "-vcodec", "png", "pipe:1"],
        capture_output=True, check=False)
    if result.returncode or not result.stdout:
        return None
    with Image.open(io.BytesIO(result.stdout)) as img:
        return img.convert("RGB")


# ---------------------------------------------------------------------------
# Frame statistics
# ---------------------------------------------------------------------------

def frame_stats(img) -> dict:
    import numpy as np
    arr = np.asarray(img, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = np.maximum(arr.max(axis=2), 1.0)
    mn = arr.min(axis=2)
    sat = ((mx - mn) / mx)
    return {
        "luma_mean": round(float(luma.mean()) / 255, 4),
        "luma_std": round(float(luma.std()) / 255, 4),
        "luma_p05": round(float(np.percentile(luma, 5)) / 255, 4),
        "luma_p95": round(float(np.percentile(luma, 95)) / 255, 4),
        "clipped_high_pct": round(float((luma >= 250).mean()) * 100, 3),
        "clipped_low_pct": round(float((luma <= 5).mean()) * 100, 3),
        "mean_rgb": [round(float(r.mean()), 1), round(float(g.mean()), 1), round(float(b.mean()), 1)],
        "saturation_mean": round(float(sat.mean()), 4),
    }


# ---------------------------------------------------------------------------
# Charts (Pillow + numpy)
# ---------------------------------------------------------------------------

CHART_BG = (16, 19, 25)
CHART_INK = (232, 236, 242)
CHART_MUTED = (130, 140, 155)


def _chart_canvas(width: int, height: int, title: str):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (width, height), CHART_BG)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("segoeui.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    draw.text((12, 8), title, fill=CHART_INK, font=font)
    return img, draw, font


def render_histogram(img, out_path: Path) -> None:
    import numpy as np
    arr = np.asarray(img, dtype=np.float32)
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    w, h = 768, 360
    canvas, draw, font = _chart_canvas(w, h, "Histogram — luma (white) + R/G/B")
    plot_h = h - 60
    base_y = h - 30
    channels = [
        (luma, (240, 240, 240)),
        (arr[..., 0], (255, 90, 90)),
        (arr[..., 1], (90, 220, 120)),
        (arr[..., 2], (100, 140, 255)),
    ]
    for data, color in channels:
        hist, _ = np.histogram(data, bins=256, range=(0, 255))
        peak = max(1, int(hist.max()))
        pts = []
        for i, count in enumerate(hist):
            x = 24 + i * (w - 48) / 255
            y = base_y - (count / peak) * plot_h
            pts.append((x, y))
        draw.line(pts, fill=color, width=1)
    draw.line([(24, base_y), (w - 24, base_y)], fill=CHART_MUTED, width=1)
    for label, x in (("0", 24), ("128", w // 2), ("255", w - 24)):
        draw.text((x - 8, base_y + 6), label, fill=CHART_MUTED, font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def _waveform_matrix(data, cols: int = 256, rows: int = 128):
    """Column-wise histogram of values 0-255 -> (rows, cols) intensity matrix."""
    import numpy as np
    h, w = data.shape
    xs = np.linspace(0, w - 1, cols).astype(int)
    matrix = np.zeros((rows, cols), dtype=np.float32)
    for ci, x in enumerate(xs):
        column = data[:, x]
        hist, _ = np.histogram(column, bins=rows, range=(0, 255))
        matrix[:, ci] = hist
    peak = max(1.0, float(matrix.max()))
    return np.clip(matrix / peak, 0, 1)


def _matrix_to_image(matrix, tint: tuple[int, int, int]):
    import numpy as np
    from PIL import Image
    rows, cols = matrix.shape
    rgb = np.zeros((rows, cols, 3), dtype=np.uint8)
    for c in range(3):
        rgb[..., c] = (matrix * tint[c]).astype(np.uint8)
    img = Image.fromarray(rgb, "RGB").resize((cols * 3, rows * 2), Image.Resampling.NEAREST)
    return img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def render_waveform(img, out_path: Path) -> None:
    import numpy as np
    arr = np.asarray(img, dtype=np.float32)
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    matrix = _waveform_matrix(luma)
    wave = _matrix_to_image(matrix, (235, 240, 245))
    canvas, draw, font = _chart_canvas(wave.width + 24, wave.height + 48, "Waveform — luma")
    canvas.paste(wave, (12, 34))
    draw.text((12, wave.height + 38), "0", fill=CHART_MUTED, font=font)
    draw.text((wave.width - 12, wave.height + 38), "255", fill=CHART_MUTED, font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def render_parade(img, out_path: Path) -> None:
    import numpy as np
    arr = np.asarray(img, dtype=np.float32)
    panels = []
    for ch, tint in ((0, (255, 90, 90)), (1, (90, 220, 120)), (2, (100, 140, 255))):
        matrix = _waveform_matrix(arr[..., ch])
        panels.append(_matrix_to_image(matrix, tint))
    gap = 8
    total_w = panels[0].width * 3 + gap * 2 + 24
    canvas, draw, font = _chart_canvas(total_w, panels[0].height + 48, "RGB parade")
    x = 12
    for panel in panels:
        canvas.paste(panel, (x, 34))
        x += panel.width + gap
    for label, lx in (("R", 12), ("G", 12 + panels[0].width + gap),
                      ("B", 12 + 2 * (panels[0].width + gap))):
        draw.text((lx + 4, panels[0].height + 38), label, fill=CHART_MUTED, font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def render_vectorscope(img, out_path: Path) -> None:
    import numpy as np
    from PIL import Image
    arr = np.asarray(img, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    cb = -0.168736 * r - 0.331264 * g + 0.5 * b + 128
    cr = 0.5 * r - 0.418688 * g - 0.081312 * b + 128
    size = 256
    grid = np.zeros((size, size), dtype=np.float32)
    xi = np.clip((cb * (size - 1) / 255).astype(int), 0, size - 1)
    yi = np.clip(((255 - cr) * (size - 1) / 255).astype(int), 0, size - 1)
    np.add.at(grid, (yi, xi), 1)
    grid = np.log1p(grid)
    peak = max(1.0, float(grid.max()))
    grid = np.clip(grid / peak, 0, 1)
    rgb = np.zeros((size, size, 3), dtype=np.uint8)
    rgb[..., 0] = (grid * 255).astype(np.uint8)
    rgb[..., 1] = (grid * 255).astype(np.uint8)
    rgb[..., 2] = (grid * 255).astype(np.uint8)
    scope = Image.fromarray(rgb, "RGB")
    canvas, draw, font = _chart_canvas(size + 24, size + 48, "Vectorscope — Cb/Cr")
    canvas.paste(scope, (12, 34))
    cx, cy = 12 + size // 2, 34 + size // 2
    draw.line([(cx - 6, cy), (cx + 6, cy)], fill=CHART_MUTED, width=1)
    draw.line([(cx, cy - 6), (cx, cy + 6)], fill=CHART_MUTED, width=1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def write_charts(img, out_dir: Path) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, fn in (("histogram.png", render_histogram), ("waveform.png", render_waveform),
                     ("parade.png", render_parade), ("vectorscope.png", render_vectorscope)):
        p = out_dir / name
        fn(img, p)
        paths.append(str(p.resolve()))
    return paths


# ---------------------------------------------------------------------------
# Shot matching
# ---------------------------------------------------------------------------

def suggest_match(stats_list: list[dict]) -> list[dict]:
    """Suggest eq/colorbalance chains that pull each shot toward the median look."""
    import statistics
    if not stats_list:
        return []
    target = {
        "luma_mean": statistics.median(s["luma_mean"] for s in stats_list),
        "luma_std": statistics.median(s["luma_std"] for s in stats_list),
        "saturation_mean": statistics.median(s["saturation_mean"] for s in stats_list),
        "r": statistics.median(s["mean_rgb"][0] for s in stats_list),
        "g": statistics.median(s["mean_rgb"][1] for s in stats_list),
        "b": statistics.median(s["mean_rgb"][2] for s in stats_list),
    }
    suggestions = []
    for s in stats_list:
        brightness = max(-0.35, min(0.35, (target["luma_mean"] - s["luma_mean"]) * 1.2))
        contrast = 1.0
        if s["luma_std"] > 0.01:
            contrast = max(0.75, min(1.35, target["luma_std"] / s["luma_std"]))
        saturation = 1.0
        if s["saturation_mean"] > 0.01:
            saturation = max(0.7, min(1.4, target["saturation_mean"] / s["saturation_mean"]))
        eq = (f"eq=brightness={brightness:.3f}:contrast={contrast:.3f}:"
              f"saturation={saturation:.3f}")
        dr = (target["r"] - s["mean_rgb"][0]) / 255
        db = (target["b"] - s["mean_rgb"][2]) / 255
        cb = f"colorbalance=rm={max(-0.3, min(0.3, dr)):.3f}:bm={max(-0.3, min(0.3, db)):.3f}"
        suggestions.append({
            "input": s.get("input"),
            "stats": s,
            "eq": eq,
            "colorbalance": cb,
            "note": "starting point; verify with charts after applying",
        })
    return suggestions


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def analyze_input(path: Path, samples: int, ffmpeg: str) -> dict:
    import media_analyze as ma
    probe = ma.ffprobe_json(path, "ffprobe")
    facts = ma.stream_facts(probe)
    duration = facts["duration"]
    is_video = bool(facts["video"]) and path.suffix.lower() not in ma.AUDIO_SUFFIXES
    frames = []
    if is_video and duration > 0:
        for i in range(samples):
            t = duration * (i + 0.5) / samples
            img = extract_frame_at(path, t, ffmpeg)
            if img is None:
                continue
            stats = frame_stats(img)
            stats["time"] = round(t, 3)
            frames.append(stats)
    else:
        img = load_image(path, ffmpeg)
        frames.append(frame_stats(img))
    if not frames:
        raise RuntimeError(f"no frames could be analyzed from {path.name}")
    keys = ("luma_mean", "luma_std", "saturation_mean", "clipped_high_pct", "clipped_low_pct")
    summary = {k: round(sum(f[k] for f in frames) / len(frames), 4) for k in keys}
    summary["mean_rgb"] = [round(sum(f["mean_rgb"][c] for f in frames) / len(frames), 1)
                           for c in range(3)]
    return {"input": str(path), "samples": frames, "summary": summary}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "charts":
            img = load_image(Path(args.input).expanduser(), args.ffmpeg)
            paths = write_charts(img, Path(args.out).expanduser())
            print(f"[code2vid] charts -> {Path(args.out).expanduser().resolve()} ({len(paths)} files)")
            return 0
        if args.command == "analyze":
            path = Path(args.input).expanduser().resolve()
            if not path.is_file():
                print(f"[code2vid] ERROR: input not found: {path}", file=sys.stderr)
                return 2
            report = analyze_input(path, args.samples, args.ffmpeg)
            if args.charts:
                img = extract_frame_at(path, 0.0, args.ffmpeg) if path.suffix.lower() not in {
                    ".png", ".jpg", ".jpeg", ".webp", ".bmp"} else load_image(path, args.ffmpeg)
                if img is not None:
                    report["charts"] = write_charts(img, Path(args.charts).expanduser())
            out = Path(args.out).expanduser() if args.out else path.with_suffix(path.suffix + ".color.json")
            out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            s = report["summary"]
            print(f"[code2vid] colour analysis -> {out.resolve()}")
            print(f"  luma {s['luma_mean']} (std {s['luma_std']}), saturation {s['saturation_mean']}, "
                  f"clip hi {s['clipped_high_pct']}% lo {s['clipped_low_pct']}%")
            return 0
        if args.command == "match":
            stats_list = []
            for raw in args.input:
                path = Path(raw).expanduser().resolve()
                if not path.is_file():
                    print(f"[code2vid] ERROR: input not found: {path}", file=sys.stderr)
                    return 2
                report = analyze_input(path, args.samples, args.ffmpeg)
                stats_list.append({"input": str(path), **report["summary"]})
            suggestions = suggest_match(stats_list)
            payload = {"inputs": stats_list, "suggestions": suggestions}
            out = Path(args.out).expanduser() if args.out else Path("shot-match.json")
            out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
            print(f"[code2vid] shot match -> {out.resolve()}")
            for sug in suggestions:
                print(f"  {Path(sug['input']).name}: {sug['eq']} | {sug['colorbalance']}")
            return 0
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())




