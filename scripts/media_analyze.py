#!/usr/bin/env python
"""code2vid media analysis: inspect a video/audio file before editing it.

Stage 2 of the editing workflow. Uses ffprobe + ffmpeg only (Pillow/numpy optional
for frame statistics and contact sheets) and writes a JSON report:

  - container/stream facts: codec, resolution, fps (avg vs r_frame_rate -> VFR hint),
    duration, bitrate, pixel format, color metadata, audio channels/sample rate
  - EBU R128 loudness (integrated LUFS, true peak, LRA)
  - black segments, frozen segments, silence segments, scene-change times
  - sampled frame statistics: luma mean/clipping, mean RGB, saturation, colour
    temperature hint, edge-energy sharpness
  - whole-file frame-difference series: duplicate-frame %, motion energy, luma flicker
  - issues list with codes and fix hints

Usage:
  python scripts/media_analyze.py --input clip.mp4 --out analysis.json \
      --contact-sheet sheet.jpg --thumbs-dir thumbs
"""
from __future__ import annotations

import argparse
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_SUFFIXES = {".avi", ".m4v", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm", ".wmv"}
AUDIO_SUFFIXES = {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav", ".wma"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="media_analyze.py",
        description="Analyze a local video/audio file for editing decisions (ffprobe + ffmpeg).",
    )
    p.add_argument("--input", required=True, help="Local media file to analyze.")
    p.add_argument("--out", default=None, help="JSON report path (default: <input>.analysis.json).")
    p.add_argument("--contact-sheet", default=None, help="Optional contact sheet image path (.jpg/.png).")
    p.add_argument("--thumbs-dir", default=None, help="Optional directory for scene thumbnails.")
    p.add_argument("--samples", type=int, default=8, help="Frames sampled for statistics (2-24; default: 8).")
    p.add_argument("--scene-threshold", type=float, default=0.3,
                   help="Scene-change score threshold 0-1 (default: 0.3).")
    p.add_argument("--json", action="store_true", help="Print the JSON report to stdout.")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    p.add_argument("--ffprobe", default="ffprobe", help="ffprobe executable or path.")
    return p.parse_args(argv)


def resolve_tool(name: str) -> str | None:
    return shutil.which(name) or (name if Path(name).is_file() else None)


def run(cmd: list[str], timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, timeout=timeout, check=False)


def text_of(result: subprocess.CompletedProcess) -> str:
    return result.stderr.decode("utf-8", errors="replace")


# ---------------------------------------------------------------------------
# Stream facts
# ---------------------------------------------------------------------------

def ffprobe_json(path: Path, ffprobe: str) -> dict:
    exe = resolve_tool(ffprobe)
    if not exe:
        raise RuntimeError("ffprobe was not found; install FFmpeg or pass --ffprobe.")
    result = run([exe, "-v", "error", "-print_format", "json", "-show_format",
                  "-show_streams", str(path)])
    if result.returncode:
        raise RuntimeError(f"ffprobe could not read {path.name}: {text_of(result).strip()}")
    try:
        return json.loads(result.stdout.decode("utf-8", errors="replace"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON for {path.name}") from exc


def parse_rate(value: str | None) -> float | None:
    if not value or value in ("0/0", "N/A"):
        return None
    if "/" in value:
        num, den = value.split("/", 1)
        try:
            den_f = float(den)
            return float(num) / den_f if den_f else None
        except ValueError:
            return None
    try:
        return float(value)
    except ValueError:
        return None


def _rotation(video: dict) -> int:
    for side in video.get("side_data_list", []) or []:
        if "rotation" in side:
            try:
                return int(float(side["rotation"]))
            except (TypeError, ValueError):
                pass
    tags = video.get("tags") or {}
    if "rotate" in tags:
        try:
            return int(float(tags["rotate"]))
        except (TypeError, ValueError):
            pass
    return 0


def stream_facts(probe: dict) -> dict:
    fmt = probe.get("format", {})
    video = None
    audio = None
    for stream in probe.get("streams", []):
        if stream.get("codec_type") == "video" and video is None:
            video = stream
        elif stream.get("codec_type") == "audio" and audio is None:
            audio = stream
    v: dict = {}
    if video:
        avg = parse_rate(video.get("avg_frame_rate"))
        real = parse_rate(video.get("r_frame_rate"))
        vfr = bool(avg and real and real > 0 and abs(avg - real) / real > 0.01)
        v = {
            "codec": video.get("codec_name"),
            "width": video.get("width"),
            "height": video.get("height"),
            "pix_fmt": video.get("pix_fmt"),
            "avg_frame_rate": round(avg, 3) if avg else None,
            "r_frame_rate": round(real, 3) if real else None,
            "vfr_suspected": vfr,
            "nb_frames": int(video["nb_frames"]) if str(video.get("nb_frames", "")).isdigit() else None,
            "color_space": video.get("color_space"),
            "color_transfer": video.get("color_transfer"),
            "color_primaries": video.get("color_primaries"),
            "bit_rate": int(video["bit_rate"]) if str(video.get("bit_rate", "")).isdigit() else None,
            "rotation": _rotation(video),
        }
    a = None
    if audio:
        a = {
            "codec": audio.get("codec_name"),
            "channels": audio.get("channels"),
            "sample_rate": int(audio["sample_rate"]) if str(audio.get("sample_rate", "")).isdigit() else None,
            "bit_rate": int(audio["bit_rate"]) if str(audio.get("bit_rate", "")).isdigit() else None,
        }
    return {
        "duration": float(fmt.get("duration", 0) or 0),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "bit_rate": int(fmt.get("bit_rate", 0) or 0),
        "format_name": fmt.get("format_name"),
        "video": v,
        "audio": a,
    }


# ---------------------------------------------------------------------------
# Loudness (EBU R128 via ebur128 filter)
# ---------------------------------------------------------------------------

def loudness(path: Path, ffmpeg: str) -> dict | None:
    exe = resolve_tool(ffmpeg)
    if not exe:
        return None
    result = run([exe, "-hide_banner", "-nostats", "-i", str(path),
                  "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = text_of(result)
    if "Summary:" not in text:
        return None
    summary = text[text.rfind("Summary:"):]
    out: dict = {}
    m = re.search(r"I:\s*(-?[\d.]+)\s*LUFS", summary)
    if m:
        out["integrated_lufs"] = float(m.group(1))
    m = re.search(r"LRA:\s*([\d.]+)\s*LU", summary)
    if m:
        out["lra_lu"] = float(m.group(1))
    m = re.search(r"Peak:\s*(-?[\d.]+)\s*dBFS", summary)
    if m:
        out["true_peak_dbtp"] = float(m.group(1))
    return out or None


# ---------------------------------------------------------------------------
# Event detection (black / freeze / silence / scene changes)
# ---------------------------------------------------------------------------

def _segments(text: str, pattern: str) -> list[dict]:
    out = []
    for m in re.finditer(pattern, text):
        out.append({k: round(float(v), 3) for k, v in m.groupdict().items() if v is not None})
    return out


def detect_black(path: Path, ffmpeg: str) -> list[dict]:
    exe = resolve_tool(ffmpeg)
    if not exe:
        return []
    result = run([exe, "-hide_banner", "-nostats", "-i", str(path), "-an",
                  "-vf", "blackdetect=d=0.1:pix_th=0.10", "-f", "null", "-"])
    text = text_of(result)
    segs = []
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", text):
        segs.append({"start": float(m.group(1)), "end": float(m.group(2)),
                     "duration": float(m.group(3))})
    return segs


def detect_freeze(path: Path, ffmpeg: str) -> list[dict]:
    exe = resolve_tool(ffmpeg)
    if not exe:
        return []
    result = run([exe, "-hide_banner", "-nostats", "-i", str(path), "-an",
                  "-vf", "freezedetect=n=0.003:d=0.5", "-f", "null", "-"])
    text = text_of(result)
    segs = []
    starts = [float(m.group(1)) for m in re.finditer(r"freeze_start:\s*([\d.]+)", text)]
    ends = [float(m.group(1)) for m in re.finditer(r"freeze_end:\s*([\d.]+)", text)]
    durs = [float(m.group(1)) for m in re.finditer(r"freeze_duration:\s*([\d.]+)", text)]
    for i, start in enumerate(starts):
        segs.append({
            "start": start,
            "end": ends[i] if i < len(ends) else None,
            "duration": durs[i] if i < len(durs) else None,
        })
    return segs


def detect_silence(path: Path, ffmpeg: str) -> list[dict]:
    exe = resolve_tool(ffmpeg)
    if not exe:
        return []
    result = run([exe, "-hide_banner", "-nostats", "-i", str(path), "-vn",
                  "-af", "silencedetect=n=-50dB:d=0.5", "-f", "null", "-"])
    text = text_of(result)
    segs = []
    starts = [float(m.group(1)) for m in re.finditer(r"silence_start:\s*(-?[\d.]+)", text)]
    ends = [float(m.group(1)) for m in re.finditer(r"silence_end:\s*([\d.]+)", text)]
    durs = [float(m.group(1)) for m in re.finditer(r"silence_duration:\s*([\d.]+)", text)]
    for i, start in enumerate(starts):
        segs.append({
            "start": max(0.0, start),
            "end": ends[i] if i < len(ends) else None,
            "duration": durs[i] if i < len(durs) else None,
        })
    return segs


def detect_scenes(path: Path, ffmpeg: str, threshold: float) -> list[dict]:
    exe = resolve_tool(ffmpeg)
    if not exe:
        return []
    result = run([exe, "-hide_banner", "-nostats", "-i", str(path), "-an",
                  "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    text = text_of(result)
    scenes = []
    for line in text.splitlines():
        if "showinfo" not in line or "pts_time:" not in line:
            continue
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            scenes.append({"time": round(float(m.group(1)), 3)})
    return scenes


# ---------------------------------------------------------------------------
# Frame sampling: luma / colour / sharpness
# ---------------------------------------------------------------------------

def extract_frame(path: Path, seconds: float, ffmpeg: str):
    exe = resolve_tool(ffmpeg)
    if not exe:
        raise RuntimeError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    result = run([exe, "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(path),
                  "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1"])
    if result.returncode or not result.stdout:
        return None
    from PIL import Image, ImageOps
    with Image.open(io.BytesIO(result.stdout)) as frame:
        return ImageOps.exif_transpose(frame).convert("RGB")


def frame_stats(image) -> dict:
    """Luma/colour/sharpness statistics for one RGB frame."""
    import numpy as np
    arr = np.asarray(image, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    gray = luma
    gx = np.abs(np.diff(gray, axis=1)).mean() if gray.shape[1] > 1 else 0.0
    gy = np.abs(np.diff(gray, axis=0)).mean() if gray.shape[0] > 1 else 0.0
    mx = np.maximum(arr.max(axis=2), 1.0)
    mn = arr.min(axis=2)
    sat = ((mx - mn) / mx).mean()
    mean_r, mean_g, mean_b = float(r.mean()), float(g.mean()), float(b.mean())
    temp = "neutral"
    if mean_r > mean_b * 1.08:
        temp = "warm"
    elif mean_b > mean_r * 1.08:
        temp = "cool"
    return {
        "luma_mean": round(float(luma.mean()) / 255, 4),
        "luma_min": round(float(luma.min()) / 255, 4),
        "luma_max": round(float(luma.max()) / 255, 4),
        "clipped_high_pct": round(float((luma >= 250).mean()) * 100, 3),
        "clipped_low_pct": round(float((luma <= 5).mean()) * 100, 3),
        "mean_rgb": [round(mean_r, 1), round(mean_g, 1), round(mean_b, 1)],
        "saturation_mean": round(float(sat), 4),
        "color_temp_hint": temp,
        "sharpness_edge_energy": round(float((gx + gy) / 2), 3),
    }


def sample_stats(path: Path, duration: float, samples: int, ffmpeg: str) -> dict | None:
    try:
        import numpy  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        return None
    per_frame = []
    for i in range(samples):
        t = duration * (i + 0.5) / samples
        img = extract_frame(path, t, ffmpeg)
        if img is None:
            continue
        stats = frame_stats(img)
        stats["time"] = round(t, 3)
        per_frame.append(stats)
    if not per_frame:
        return None
    def avg(key: str) -> float:
        return round(sum(f[key] for f in per_frame) / len(per_frame), 4)
    temps = [f["color_temp_hint"] for f in per_frame]
    return {
        "samples": per_frame,
        "luma_mean": avg("luma_mean"),
        "clipped_high_pct": avg("clipped_high_pct"),
        "clipped_low_pct": avg("clipped_low_pct"),
        "saturation_mean": avg("saturation_mean"),
        "sharpness_edge_energy": avg("sharpness_edge_energy"),
        "color_temp_hint": max(set(temps), key=temps.count),
    }


# ---------------------------------------------------------------------------
# Whole-file frame-difference series (duplicates, motion, flicker)
# ---------------------------------------------------------------------------

def frame_diff_series(path: Path, ffmpeg: str, width: int = 64, height: int = 36) -> dict | None:
    """Decode the whole video at low resolution and measure frame-to-frame change."""
    try:
        import numpy as np
    except ImportError:
        return None
    exe = resolve_tool(ffmpeg)
    if not exe:
        return None
    result = run([exe, "-v", "error", "-i", str(path), "-an",
                  "-vf", f"scale={width}:{height},format=gray", "-f", "rawvideo", "pipe:1"],
                 timeout=600)
    raw = result.stdout
    frame_size = width * height
    count = len(raw) // frame_size
    if count < 3:
        return None
    frames = np.frombuffer(raw[:count * frame_size], dtype=np.uint8).reshape(count, frame_size)
    frames = frames.astype(np.float32)
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=1)          # per-frame change 0-255
    luma = frames.mean(axis=1)
    second = np.abs(np.diff(luma, n=2)) if count >= 3 else np.array([0.0])
    duplicate_pct = float((diffs < 0.5).mean()) * 100
    return {
        "frames_analyzed": int(count),
        "duplicate_frames_pct": round(duplicate_pct, 2),
        "motion_energy_mean": round(float(diffs.mean()), 3),
        "motion_energy_max": round(float(diffs.max()), 3),
        "luma_flicker_index": round(float(second.mean()), 4),
        "luma_mean_series_min": round(float(luma.min()) / 255, 4),
        "luma_mean_series_max": round(float(luma.max()) / 255, 4),
    }


# ---------------------------------------------------------------------------
# Contact sheet + thumbnails
# ---------------------------------------------------------------------------

def make_contact_sheet(path: Path, duration: float, out: Path, ffmpeg: str,
                       samples: int = 8, thumbs_dir: Path | None = None) -> list[str]:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    cell_w, cell_h, label_h, gap, margin = 420, 236, 34, 14, 20
    items = []
    for i in range(samples):
        t = duration * (i + 0.5) / samples
        img = extract_frame(path, t, ffmpeg)
        if img is None:
            continue
        items.append((img, f"{t:.2f}s"))
        if thumbs_dir is not None:
            thumbs_dir.mkdir(parents=True, exist_ok=True)
            thumb = ImageOps.contain(img, (cell_w, cell_h), method=Image.Resampling.LANCZOS)
            thumb.save(thumbs_dir / f"thumb-{i + 1:02d}-{t:.2f}s.jpg", quality=88)
    if not items:
        return []
    cols = min(3, len(items))
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (margin * 2 + cols * cell_w + (cols - 1) * gap,
                              margin * 2 + rows * (cell_h + label_h) + (rows - 1) * gap),
                      (18, 21, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("segoeui.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for i, (img, label) in enumerate(items):
        x = margin + (i % cols) * (cell_w + gap)
        y = margin + (i // cols) * (cell_h + label_h + gap)
        thumb = ImageOps.contain(img, (cell_w, cell_h), method=Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x + (cell_w - thumb.width) // 2, y + (cell_h - thumb.height) // 2))
        draw.text((x + 4, y + cell_h + 8), f"{path.name} · {label}", fill=(238, 241, 246), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in {".jpg", ".jpeg"}:
        sheet.save(out, quality=90, optimize=True)
    else:
        sheet.save(out, optimize=True)
    return [label for _, label in items]


# ---------------------------------------------------------------------------
# Issues
# ---------------------------------------------------------------------------

def build_issues(facts: dict, analysis: dict) -> list[dict]:
    issues: list[dict] = []

    def add(level: str, code: str, message: str, fix: str) -> None:
        issues.append({"level": level, "code": code, "message": message, "fix": fix})

    v = facts.get("video") or {}
    a = facts.get("audio")
    if v:
        if v.get("vfr_suspected"):
            add("warning", "W_VFR",
                f"variable frame rate suspected (avg {v.get('avg_frame_rate')} vs r {v.get('r_frame_rate')})",
                "normalize with fps=<target> in the timeline renderer before cutting")
        if (v.get("width") or 0) < 1280:
            add("warning", "W_LOW_RES", f"low resolution {v.get('width')}x{v.get('height')}",
                "do not upscale; deliver at native size or re-shoot")
        fps = v.get("avg_frame_rate") or 0
        if fps and fps < 24:
            add("warning", "W_LOW_FPS", f"low frame rate {fps} fps",
                "fine for stylized content; avoid fast motion")
        if not a:
            add("info", "I_NO_AUDIO", "no audio stream", "add music/voiceover in the timeline")
    if a and a.get("loudness"):
        lufs = a["loudness"].get("integrated_lufs")
        peak = a["loudness"].get("true_peak_dbtp")
        if lufs is not None and lufs > -10:
            add("warning", "W_LOUD", f"integrated loudness {lufs} LUFS is hot",
                "target -14 LUFS (web) or -16 LUFS (podcast); use loudnorm")
        if lufs is not None and lufs < -30:
            add("warning", "W_QUIET", f"integrated loudness {lufs} LUFS is very quiet",
                "normalize with loudnorm to the platform target")
        if peak is not None and peak > -0.5:
            add("warning", "W_PEAK", f"true peak {peak} dBTP risks clipping",
                "limit to <= -1 dBTP")
    stats = analysis.get("frame_stats") or {}
    if stats:
        if stats.get("clipped_high_pct", 0) > 2.0:
            add("warning", "W_CLIPPED_HIGHLIGHTS",
                f"{stats['clipped_high_pct']}% of sampled pixels are clipped highlights",
                "reduce exposure/contrast; clipped detail cannot be recovered")
        if stats.get("clipped_low_pct", 0) > 5.0:
            add("warning", "W_CRUSHED_SHADOWS",
                f"{stats['clipped_low_pct']}% of sampled pixels are crushed blacks",
                "lift shadows slightly; crushed detail cannot be recovered")
        if stats.get("luma_mean", 0.5) < 0.12:
            add("warning", "W_DARK", f"very dark footage (mean luma {stats['luma_mean']})",
                "check exposure; lift gamma or add fill light")
        if stats.get("luma_mean", 0.5) > 0.85:
            add("warning", "W_BRIGHT", f"very bright footage (mean luma {stats['luma_mean']})",
                "reduce exposure; protect highlights")
    diff = analysis.get("frame_diff") or {}
    if diff:
        if diff.get("duplicate_frames_pct", 0) > 25:
            add("warning", "W_DUPLICATE_FRAMES",
                f"{diff['duplicate_frames_pct']}% of frames are near-duplicates",
                "check for a low source fps or a stalled capture; consider frame interpolation")
        if diff.get("luma_flicker_index", 0) > 1.5:
            add("warning", "W_FLICKER",
                f"luma flicker index {diff['luma_flicker_index']} suggests unstable exposure",
                "apply deflicker or re-shoot with locked exposure")
    if analysis.get("black_segments"):
        total = sum(s.get("duration", 0) for s in analysis["black_segments"])
        add("info", "I_BLACK_SEGMENTS",
            f"{len(analysis['black_segments'])} black segment(s), {total:.2f}s total",
            "trim black heads/tails or use them as fade points")
    if analysis.get("freeze_segments"):
        add("warning", "W_FREEZE_SEGMENTS",
            f"{len(analysis['freeze_segments'])} frozen segment(s) detected",
            "cut or replace frozen frames; check for a stalled capture")
    if analysis.get("silence_segments"):
        total = sum(s.get("duration", 0) or 0 for s in analysis["silence_segments"])
        if total > 1.0:
            add("info", "I_SILENCE",
                f"{len(analysis['silence_segments'])} silence segment(s), {total:.2f}s total",
                "fill with room tone, music or tighten the cut")
    return issues


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def analyze(path: Path, args: argparse.Namespace) -> dict:
    probe = ffprobe_json(path, args.ffprobe)
    facts = stream_facts(probe)
    duration = facts["duration"]
    is_video = bool(facts["video"]) and path.suffix.lower() not in AUDIO_SUFFIXES
    analysis: dict = {}
    if is_video and duration > 0:
        analysis["black_segments"] = detect_black(path, args.ffmpeg)
        analysis["freeze_segments"] = detect_freeze(path, args.ffmpeg)
        analysis["scene_changes"] = detect_scenes(path, args.ffmpeg, args.scene_threshold)
        analysis["frame_stats"] = sample_stats(path, duration, args.samples, args.ffmpeg)
        analysis["frame_diff"] = frame_diff_series(path, args.ffmpeg)
    if facts["audio"]:
        analysis["silence_segments"] = detect_silence(path, args.ffmpeg)
        facts["audio"]["loudness"] = loudness(path, args.ffmpeg)
    issues = build_issues(facts, analysis)
    return {
        "input": str(path),
        "analyzed_at": None,
        "facts": facts,
        "analysis": analysis,
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    path = Path(args.input).expanduser().resolve()
    if not path.is_file():
        print(f"[code2vid] ERROR: input file not found: {path}", file=sys.stderr)
        return 2
    if not 2 <= args.samples <= 24:
        print("[code2vid] ERROR: --samples must be between 2 and 24", file=sys.stderr)
        return 2
    if not 0.05 <= args.scene_threshold <= 0.95:
        print("[code2vid] ERROR: --scene-threshold must be between 0.05 and 0.95", file=sys.stderr)
        return 2
    out = Path(args.out).expanduser() if args.out else path.with_suffix(path.suffix + ".analysis.json")
    try:
        report = analyze(path, args)
        if args.contact_sheet:
            sheet_path = Path(args.contact_sheet).expanduser()
            thumbs = Path(args.thumbs_dir).expanduser() if args.thumbs_dir else None
            labels = make_contact_sheet(path, report["facts"]["duration"], sheet_path,
                                        args.ffmpeg, args.samples, thumbs)
            report["contact_sheet"] = str(sheet_path.resolve()) if labels else None
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        v = report["facts"]["video"]
        a = report["facts"]["audio"]
        print(f"[code2vid] analysis -> {out.resolve()}")
        if v:
            print(f"  video: {v.get('width')}x{v.get('height')} {v.get('codec')} "
                  f"{v.get('avg_frame_rate')} fps, {report['facts']['duration']:.2f}s"
                  f"{' (VFR suspected)' if v.get('vfr_suspected') else ''}")
        if a:
            lufs = (a.get("loudness") or {}).get("integrated_lufs")
            print(f"  audio: {a.get('codec')} {a.get('channels')}ch {a.get('sample_rate')} Hz"
                  f"{f', {lufs} LUFS' if lufs is not None else ''}")
        for issue in report["issues"]:
            print(f"  [{issue['level'].upper()}] {issue['code']}: {issue['message']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())






