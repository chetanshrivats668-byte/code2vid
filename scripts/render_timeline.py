#!/usr/bin/env python
"""code2vid timeline renderer: edit footage, images, text and audio from a timeline JSON.

Consumes a timeline project (see scripts/timeline.py for the schema) and renders a
finished video with ffmpeg:

  - multi-track video/image/text/graphics overlays on a primary video track
  - per-clip trim (in-point), speed (setpts + atempo), fit (cover/contain/stretch),
    effects (eq, curves, hue, colorbalance, lut3d, unsharp, gblur, vignette, noise,
    chromakey, colorkey, hqdn3d, deshake, deflicker, grayscale, flip, crop, pad, rotate)
  - transitions between contiguous clips (xfade: crossfade/fade/wipe/slide/circle/
    radial/smooth/pixelize/dissolve/hblur/zoomin/fadeblack/fadewhite)
  - audio: per-clip gain/fades, speed, multi-track amix, optional ducking
    (sidechaincompress), master gain, loudnorm
  - subtitles: SRT/VTT burned in via ASS (scripts/subtitles.py)
  - export profiles (presets/export-profiles.json) + CLI overrides
  - ffprobe verification, contact sheet, key frames, JSON render report

Usage:
  python scripts/render_timeline.py --timeline project.json --out final.mp4 \
      --profile youtube-1080p --contact-sheet sheet.jpg --metadata report.json
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import timeline as tlmod  # noqa: E402

VERSION = "3.0.0"
PROFILES_PATH = SKILL_ROOT / "presets" / "export-profiles.json"

MODE_DEFAULTS = {
    "fast": {"crf": 24, "preset": "veryfast"},
    "balanced": {"crf": 18, "preset": "medium"},
    "professional": {"crf": 16, "preset": "slow"},
    "extreme": {"crf": 14, "preset": "slower"},
}
MODE_ALIASES = {
    "fast": "fast", "balanced": "balanced",
    "professional": "professional", "pro": "professional",
    "cinematic": "extreme", "extreme": "extreme",
}

XFADE_MAP = {
    "crossfade": "fade", "fade": "fade", "fadeblack": "fadeblack", "fadewhite": "fadewhite",
    "wipeleft": "wipeleft", "wiperight": "wiperight", "wipeup": "wipeup", "wipedown": "wipedown",
    "slideleft": "slideleft", "slideright": "slideright", "slideup": "slideup", "slidedown": "slidedown",
    "circleopen": "circleopen", "circleclose": "circleclose", "radial": "radial",
    "smoothleft": "smoothleft", "smoothright": "smoothright", "smoothup": "smoothup",
    "smoothdown": "smoothdown", "pixelize": "pixelize", "dissolve": "dissolve",
    "hblur": "hblur", "zoomin": "zoomin",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="render_timeline.py",
        description="Render a code2vid timeline JSON project to a finished video.",
    )
    p.add_argument("--version", action="version", version=f"code2vid {VERSION}")
    p.add_argument("--timeline", required=True, help="Timeline JSON path.")
    p.add_argument("--out", required=True, help="Output path (.mp4/.webm/.mov/.gif).")
    p.add_argument("--profile", default=None, help="Export profile name (presets/export-profiles.json).")
    p.add_argument("--mode", default=None,
                   help="Quality mode: fast|balanced|professional|extreme (aliases: pro, cinematic).")
    p.add_argument("--width", type=int, default=None, help="Output width override.")
    p.add_argument("--height", type=int, default=None, help="Output height override.")
    p.add_argument("--fps", type=float, default=None, help="Output fps override.")
    p.add_argument("--crf", type=int, default=None, help="Video CRF override.")
    p.add_argument("--preset", default=None, help="x264 preset override.")
    p.add_argument("--audio-bitrate", default=None, help="Audio bitrate override (e.g. 192k).")
    p.add_argument("--loudnorm", type=float, default=None, help="Integrated LUFS target override.")
    p.add_argument("--no-loudnorm", action="store_true", help="Disable loudness normalization.")
    p.add_argument("--contact-sheet", default=None, help="Write a QA contact sheet image.")
    p.add_argument("--key-frames", default=None, help="Directory for full-res key frame PNGs.")
    p.add_argument("--key-times", default=None, help="Comma-separated key frame times in seconds.")
    p.add_argument("--png-sequence", default=None, help="Also write a PNG frame sequence to this directory.")
    p.add_argument("--metadata", default=None, help="Write a JSON render report to this path.")
    p.add_argument("--json", action="store_true", help="Print the render report as JSON.")
    p.add_argument("--keep-temp", action="store_true", help="Keep intermediate files.")
    p.add_argument("--temp-dir", default=None, help="Use this directory for intermediates.")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable or path.")
    p.add_argument("--ffprobe", default="ffprobe", help="ffprobe executable or path.")
    p.add_argument("--quiet", action="store_true", help="Suppress progress output.")
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class RenderError(RuntimeError):
    pass


def resolve_tool(name: str) -> str | None:
    return shutil.which(name) or (name if Path(name).is_file() else None)


def run_ffmpeg(ffmpeg: str, args: list[str], cwd: Path | None = None,
               timeout: int = 3600) -> None:
    exe = resolve_tool(ffmpeg)
    if not exe:
        raise RenderError("ffmpeg was not found; install FFmpeg or pass --ffmpeg.")
    cmd = [exe, "-hide_banner", "-nostats", "-y"] + args
    result = subprocess.run(cmd, capture_output=True, cwd=str(cwd) if cwd else None,
                            timeout=timeout, check=False)
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        tail = "\n".join(detail.splitlines()[-12:])
        raise RenderError(f"ffmpeg failed ({result.returncode}):\n{tail}")


def load_profiles() -> dict:
    if PROFILES_PATH.is_file():
        try:
            data = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
            return data.get("profiles", {})
        except (OSError, json.JSONDecodeError):
            pass
    return {}


def resolve_settings(tl: dict, args: argparse.Namespace, profiles: dict) -> dict:
    """Merge timeline defaults, export profile, quality mode and CLI overrides."""
    profile_name = args.profile or (tl.get("export") or {}).get("profile")
    profile = dict(profiles.get(profile_name, {})) if profile_name else {}
    if profile_name and profile_name not in profiles:
        raise RenderError(f"unknown export profile: {profile_name} "
                          f"(available: {', '.join(sorted(profiles)) or 'none'})")
    mode = None
    if args.mode:
        mode = MODE_ALIASES.get(args.mode.lower())
        if not mode:
            raise RenderError(f"unknown mode: {args.mode} (use fast|balanced|professional|extreme)")
    s = {
        "profile": profile_name,
        "mode": mode,
        "width": args.width or profile.get("width") or tl.get("width", 1920),
        "height": args.height or profile.get("height") or tl.get("height", 1080),
        "fps": args.fps or profile.get("fps") or tl.get("fps", 30),
        "vcodec": profile.get("vcodec", "libx264"),
        "crf": args.crf if args.crf is not None else profile.get("crf", 18),
        "preset": args.preset or profile.get("preset", "medium"),
        "pix_fmt": profile.get("pix_fmt", "yuv420p"),
        "acodec": profile.get("acodec", "aac"),
        "abitrate": args.audio_bitrate or profile.get("abitrate", "192k"),
        "ar": profile.get("ar", 48000),
        "loudnorm": profile.get("loudnorm", None),
        "faststart": profile.get("faststart", True),
        "container": profile.get("container", "mp4"),
        "vprofile": profile.get("profile"),
    }
    if mode:
        s["crf"] = args.crf if args.crf is not None else MODE_DEFAULTS[mode]["crf"]
        s["preset"] = args.preset or MODE_DEFAULTS[mode]["preset"]
    if args.loudnorm is not None:
        s["loudnorm"] = args.loudnorm
    if args.no_loudnorm:
        s["loudnorm"] = None
    s["width"] = int(s["width"]) // 2 * 2
    s["height"] = int(s["height"]) // 2 * 2
    return s


def parse_color(value: str | None, default: str = "black") -> str:
    """Normalize a CSS-ish colour to an ffmpeg colour string."""
    if not value:
        return default
    v = str(value).strip()
    if v.startswith("#"):
        return "0x" + v[1:]
    return v


def fit_filters(fit: str, width: int, height: int, background: str = "black") -> list[str]:
    """Scale/crop/pad a video or image to exactly width x height."""
    if fit == "stretch":
        return [f"scale={width}:{height}"]
    if fit == "contain":
        return [f"scale={width}:{height}:force_original_aspect_ratio=decrease",
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color={parse_color(background)}"]
    # cover (default): fill and centre-crop
    return [f"scale={width}:{height}:force_original_aspect_ratio=increase",
            f"crop={width}:{height}"]


# ---------------------------------------------------------------------------
# Effects -> ffmpeg filters
# ---------------------------------------------------------------------------

def _num(params: dict, key: str, default: float) -> float:
    try:
        return float(params.get(key, default))
    except (TypeError, ValueError):
        return default


def build_effect_filters(effects: list | None, warnings: list[str], clip_id: str) -> list[str]:
    """Translate a clip's effects list into ffmpeg video filter strings."""
    out: list[str] = []
    for effect in effects or []:
        if not isinstance(effect, dict):
            continue
        etype = str(effect.get("type", "")).lower()
        p = effect.get("params") or {}
        if etype == "eq":
            out.append("eq=brightness={}:contrast={}:saturation={}:gamma={}".format(
                _num(p, "brightness", 0), _num(p, "contrast", 1),
                _num(p, "saturation", 1), _num(p, "gamma", 1)))
        elif etype == "hue":
            out.append(f"hue=h={_num(p, 'h', 0)}:s={_num(p, 's', 1)}")
        elif etype == "curves":
            if p.get("preset"):
                out.append(f"curves=preset={p['preset']}")
            else:
                parts = []
                for ch in ("r", "g", "b", "master"):
                    pts = p.get(ch)
                    if pts:
                        parts.append(f"{ch}=" + " ".join(f"{x}/{y}" for x, y in pts))
                if parts:
                    out.append("curves=" + ":".join(parts))
        elif etype == "colorbalance":
            keys = ("rs", "gs", "bs", "rm", "gm", "bm", "rh", "gh", "bh")
            out.append("colorbalance=" + ":".join(f"{k}={_num(p, k, 0)}" for k in keys))
        elif etype == "lut3d":
            if p.get("file"):
                out.append(f"lut3d=file='{p['file']}'")
            else:
                warnings.append(f"clip {clip_id}: lut3d effect without params.file skipped")
        elif etype == "unsharp":
            out.append("unsharp=lx={}:ly={}:la={}".format(
                _num(p, "lx", 5), _num(p, "ly", 5), _num(p, "amount", 1.0)))
        elif etype == "gblur":
            out.append(f"gblur=sigma={_num(p, 'sigma', 2)}")
        elif etype == "vignette":
            out.append(f"vignette=angle={_num(p, 'angle', 0.5)}")
        elif etype == "noise":
            out.append(f"noise=alls={_num(p, 'strength', 8)}:allf=t+u")
        elif etype == "fade":
            ftype = p.get("type", "in")
            out.append(f"fade=t={ftype}:st={_num(p, 'start', 0)}:d={_num(p, 'duration', 0.5)}")
        elif etype == "chromakey":
            out.append("chromakey=color={}:similarity={}:blend={}".format(
                parse_color(p.get("color"), "green"), _num(p, "similarity", 0.1),
                _num(p, "blend", 0.05)))
        elif etype == "colorkey":
            out.append("colorkey=color={}:similarity={}:blend={}".format(
                parse_color(p.get("color"), "green"), _num(p, "similarity", 0.1),
                _num(p, "blend", 0.05)))
        elif etype == "hqdn3d":
            out.append("hqdn3d={}:{}:{}:{}".format(
                _num(p, "luma_spatial", 4), _num(p, "chroma_spatial", 3),
                _num(p, "luma_tmp", 6), _num(p, "chroma_tmp", 4.5)))
        elif etype == "deshake":
            out.append("deshake")
        elif etype == "deflicker":
            out.append("deflicker")
        elif etype == "grayscale":
            out.append("hue=s=0")
        elif etype == "hflip":
            out.append("hflip")
        elif etype == "vflip":
            out.append("vflip")
        elif etype == "crop":
            out.append("crop={}:{}:{}:{}".format(
                int(_num(p, "w", 0)) or "iw", int(_num(p, "h", 0)) or "ih",
                int(_num(p, "x", 0)), int(_num(p, "y", 0))))
        elif etype == "pad":
            out.append("pad={}:{}:{}:{}:color={}".format(
                int(_num(p, "w", 0)) or "iw", int(_num(p, "h", 0)) or "ih",
                int(_num(p, "x", 0)), int(_num(p, "y", 0)),
                parse_color(p.get("color"), "black")))
        elif etype == "rotate":
            out.append(f"rotate={_num(p, 'angle', 0)}*PI/180:ow=rotw(iw):oh=roth(ih):c=none")
        else:
            warnings.append(f"clip {clip_id}: unknown effect type '{etype}' skipped")
    return out


# ---------------------------------------------------------------------------
# Text clips -> transparent PNG (Pillow)
# ---------------------------------------------------------------------------

FONT_FALLBACKS = [
    "segoeuib.ttf", "segoeui.ttf", "arialbd.ttf", "arial.ttf",
    "DejaVuSans-Bold.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf",
]


def _load_font(name: str | None, size: int, warnings: list[str], clip_id: str):
    from PIL import ImageFont
    candidates = []
    if name:
        candidates.append(name)
        if not str(name).lower().endswith((".ttf", ".otf", ".ttc")):
            candidates.append(f"{name}.ttf")
    candidates += FONT_FALLBACKS
    for cand in candidates:
        try:
            return ImageFont.truetype(cand, size)
        except OSError:
            continue
    warnings.append(f"clip {clip_id}: no TrueType font found; using Pillow default bitmap font")
    return ImageFont.load_default()


def _wrap_lines(text: str, font, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in str(text).split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = f"{current} {word}"
            if font.getlength(trial) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def render_text_png(text: dict, out_path: Path, canvas_w: int, warnings: list[str],
                    clip_id: str) -> tuple[int, int]:
    """Render a text clip to a transparent PNG. Returns (width, height)."""
    from PIL import Image, ImageDraw, ImageFilter
    content = str(text.get("content", ""))
    size = int(text.get("size", 64))
    font = _load_font(text.get("font"), size, warnings, clip_id)
    color = text.get("color", "#ffffff")
    stroke = int(text.get("stroke", 0))
    stroke_color = text.get("stroke_color", "#000000")
    align = text.get("align", "center")
    line_height = float(text.get("line_height", 1.2))
    padding = int(text.get("padding", 24))
    max_width = int(text.get("max_width", int(canvas_w * 0.8)))
    lines = _wrap_lines(content, font, max_width)
    ascent, descent = font.getmetrics()
    line_h = int((ascent + descent) * line_height)
    widths = [font.getlength(line) for line in lines]
    text_w = int(max(widths)) if widths else 0
    text_h = line_h * len(lines)
    img_w = text_w + padding * 2 + stroke * 2
    img_h = text_h + padding * 2 + stroke * 2
    img = Image.new("RGBA", (max(1, img_w), max(1, img_h)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    background = text.get("background")
    if background:
        draw.rectangle([0, 0, img_w - 1, img_h - 1], fill=background)
    shadow = text.get("shadow")
    y = padding + stroke
    for line, w in zip(lines, widths):
        if align == "left":
            x = padding + stroke
        elif align == "right":
            x = img_w - padding - stroke - w
        else:
            x = (img_w - w) / 2
        if shadow:
            sx = x + float(shadow.get("offset_x", 4))
            sy = y + float(shadow.get("offset_y", 4))
            draw.text((sx, sy), line, font=font, fill=shadow.get("color", "#000000"))
        draw.text((x, y), line, font=font, fill=color,
                  stroke_width=stroke, stroke_fill=stroke_color)
        y += line_h
    if shadow and float(shadow.get("blur", 0)) > 0:
        blurred = img.filter(ImageFilter.GaussianBlur(float(shadow["blur"])))
        img = Image.alpha_composite(blurred, img)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return img.size


# ---------------------------------------------------------------------------
# Clip intermediates
# ---------------------------------------------------------------------------

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def atempo_chain(speed: float) -> list[str]:
    filters: list[str] = []
    s = float(speed)
    while s > 2.0:
        filters.append("atempo=2.0")
        s /= 2.0
    while s < 0.5:
        filters.append("atempo=0.5")
        s /= 0.5
    if abs(s - 1.0) > 1e-6:
        filters.append(f"atempo={s:.6f}")
    return filters


def render_video_intermediate(clip: dict, src: Path, out_path: Path, settings: dict,
                              warnings: list[str], handle: float = 0.0,
                              background: str = "black") -> None:
    cid = clip.get("id", "?")
    dur = float(clip["duration"]) + handle
    speed = tlmod.clip_speed(clip)
    src_in = tlmod.clip_source_in(clip)
    src_dur = dur * speed
    fps, w, h = settings["fps"], settings["width"], settings["height"]
    filters: list[str] = []
    if abs(speed - 1.0) > 1e-6:
        filters.append(f"setpts=PTS/{speed}")
    filters.append(f"fps={fps}")
    filters += fit_filters(clip.get("fit", "cover"), w, h, background)
    filters += build_effect_filters(clip.get("effects"), warnings, cid)
    filters.append("setsar=1")
    filters.append("format=yuv420p")
    if handle > 0:
        filters.append(f"tpad=stop_mode=clone:stop_duration={handle:.3f}")
    cmd = ["-ss", f"{src_in:.3f}", "-t", f"{src_dur:.3f}", "-i", str(src), "-an",
           "-vf", ",".join(filters), "-r", str(fps), "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
           "-pix_fmt", "yuv420p", str(out_path)]
    run_ffmpeg(settings["ffmpeg"], cmd)


def render_image_intermediate(clip: dict, src: Path, out_path: Path, settings: dict,
                              warnings: list[str], background: str = "black") -> None:
    cid = clip.get("id", "?")
    dur = float(clip["duration"])
    fps, w, h = settings["fps"], settings["width"], settings["height"]
    filters = [f"fps={fps}"]
    filters += fit_filters(clip.get("fit", "cover"), w, h, background)
    filters += build_effect_filters(clip.get("effects"), warnings, cid)
    filters.append("setsar=1")
    filters.append("format=yuv420p")
    cmd = ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src), "-an",
           "-vf", ",".join(filters), "-r", str(fps), "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
           "-pix_fmt", "yuv420p", str(out_path)]
    run_ffmpeg(settings["ffmpeg"], cmd)


def render_audio_intermediate(clip: dict, src: Path, out_path: Path, settings: dict,
                              warnings: list[str]) -> None:
    dur = float(clip["duration"])
    speed = tlmod.clip_speed(clip)
    src_in = tlmod.clip_source_in(clip)
    src_dur = dur * speed
    audio = clip.get("audio") or {}
    ar = settings["ar"]
    afilters = atempo_chain(speed)
    afilters.append(f"aresample={ar}")
    afilters.append("aformat=sample_fmts=fltp:channel_layouts=stereo")
    gain = float(audio.get("gain_db", 0) or 0)
    if gain:
        afilters.append(f"volume={gain}dB")
    fade_in = float(audio.get("fade_in", 0.05) or 0)
    fade_out = float(audio.get("fade_out", 0.05) or 0)
    if fade_in > 0:
        afilters.append(f"afade=t=in:st=0:d={fade_in}")
    if fade_out > 0:
        afilters.append(f"afade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out}")
    afilters.append(f"atrim=0:{dur:.3f}")
    afilters.append("asetpts=PTS-STARTPTS")
    cmd = ["-ss", f"{src_in:.3f}", "-t", f"{src_dur:.3f}", "-i", str(src), "-vn",
           "-af", ",".join(afilters), "-c:a", "pcm_s16le", "-ar", str(ar), "-ac", "2",
           str(out_path)]
    run_ffmpeg(settings["ffmpeg"], cmd)


def probe_media(path: Path, ffprobe: str) -> dict | None:
    exe = resolve_tool(ffprobe)
    if not exe:
        return None
    result = subprocess.run(
        [exe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, check=False)
    if result.returncode:
        return None
    try:
        return json.loads(result.stdout.decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return None


def has_audio_stream(path: Path, ffprobe: str) -> bool:
    probe = probe_media(path, ffprobe)
    if not probe:
        return False
    return any(s.get("codec_type") == "audio" for s in probe.get("streams", []))


# ---------------------------------------------------------------------------
# Video assembly
# ---------------------------------------------------------------------------

def effective_transition(prev_clip: dict, clip: dict) -> dict | None:
    """Transition between two contiguous clips: clip.transition_in or prev.transition_out."""
    if abs(float(clip["start"]) - tlmod.clip_end(prev_clip)) > 1e-6:
        return None
    tr = clip.get("transition_in") or prev_clip.get("transition_out")
    return tr if isinstance(tr, dict) else None


def render_black_filler(path: Path, duration: float, settings: dict, background: str) -> None:
    w, h, fps = settings["width"], settings["height"], settings["fps"]
    cmd = ["-f", "lavfi",
           "-i", f"color=c={parse_color(background)}:s={w}x{h}:r={fps}:d={duration:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
           "-pix_fmt", "yuv420p", str(path)]
    run_ffmpeg(settings["ffmpeg"], cmd)


def build_primary_segments(tl: dict, track: dict, settings: dict, base_dir: Path,
                           temp_dir: Path, warnings: list[str]) -> list[dict]:
    """Render one intermediate per clip (plus black fillers for gaps)."""
    clips = sorted(track["clips"], key=lambda c: float(c["start"]))
    background = tl.get("background", "#000000")
    total = tlmod.timeline_duration(tl)
    transitions: list[dict | None] = [None]
    for i in range(1, len(clips)):
        transitions.append(effective_transition(clips[i - 1], clips[i]))
    segments: list[dict] = []
    cursor = 0.0
    for i, clip in enumerate(clips):
        start = float(clip["start"])
        if start > cursor + 1e-6:
            gap = start - cursor
            gap_path = temp_dir / f"gap-{i:03d}.mp4"
            render_black_filler(gap_path, gap, settings, background)
            segments.append({"path": gap_path, "duration": gap, "handle": 0.0,
                             "transition": None, "clip": None})
        handle = 0.0
        if i + 1 < len(clips) and transitions[i + 1]:
            handle = min(float(transitions[i + 1].get("duration", 0.5)),
                         float(clip["duration"]))
        out = temp_dir / f"clip-{i:03d}.mp4"
        kind = track["type"]
        src = tlmod.resolve_source(clip, base_dir)
        if kind == "video" or (kind == "graphics" and src and src.suffix.lower() not in IMAGE_SUFFIXES):
            render_video_intermediate(clip, src, out, settings, warnings,
                                      handle=handle, background=background)
        elif kind in ("image", "graphics"):
            render_image_intermediate(clip, src, out, settings, warnings, background=background)
        else:
            raise RenderError(f"track {track.get('id')}: unsupported primary track type {kind}")
        segments.append({"path": out, "duration": float(clip["duration"]) + handle,
                         "handle": handle, "transition": transitions[i], "clip": clip})
        cursor = start + float(clip["duration"])
    if total > cursor + 1e-6:
        gap = total - cursor
        gap_path = temp_dir / "gap-tail.mp4"
        render_black_filler(gap_path, gap, settings, background)
        segments.append({"path": gap_path, "duration": gap, "handle": 0.0,
                         "transition": None, "clip": None})
    return segments


def chain_segments(segments: list[dict], settings: dict) -> tuple[list[str], list[str], str]:
    """Build ffmpeg inputs + filtergraph that chains segments with xfade/concat."""
    fps = settings["fps"]
    inputs: list[str] = []
    filters: list[str] = []
    for i, seg in enumerate(segments):
        inputs += ["-i", str(seg["path"])]
        filters.append(f"[{i}:v]fps={fps},format=yuv420p,setsar=1[v{i}]")
    chain = "v0"
    timeline_end = segments[0]["duration"] - segments[0]["handle"]
    for i in range(1, len(segments)):
        seg = segments[i]
        tr = seg["transition"]
        if tr:
            d = min(float(tr.get("duration", 0.5)), segments[i - 1]["duration"],
                    seg["duration"])
            xname = XFADE_MAP.get(str(tr.get("type", "crossfade")).lower(), "fade")
            filters.append(f"[{chain}][v{i}]xfade=transition={xname}:duration={d:.3f}:"
                           f"offset={timeline_end:.3f}[x{i}]")
            chain = f"x{i}"
        else:
            filters.append(f"[{chain}][v{i}]concat=n=2:v=1:a=0[c{i}]")
            chain = f"c{i}"
        timeline_end += seg["duration"] - seg["handle"]
    return inputs, filters, chain


def anchor_xy(anchor: str, x0: float, y0: float) -> tuple[str, str]:
    if anchor == "center":
        return f"(W-w)/2+{x0}", f"(H-h)/2+{y0}"
    if anchor == "top-center":
        return f"(W-w)/2+{x0}", f"{y0}"
    if anchor == "bottom-center":
        return f"(W-w)/2+{x0}", f"H-h+{y0}"
    if anchor == "bottom-left":
        return f"{x0}", f"H-h+{y0}"
    if anchor == "bottom-right":
        return f"W-w+{x0}", f"H-h+{y0}"
    if anchor == "top-right":
        return f"W-w+{x0}", f"{y0}"
    return f"{x0}", f"{y0}"


def add_overlay_clips(tl: dict, overlay_tracks: list[dict], settings: dict, base_dir: Path,
                      temp_dir: Path, warnings: list[str], inputs: list[str],
                      filters: list[str], chain: str, next_index: int) -> tuple[list[str], list[str], str, int]:
    fps = settings["fps"]
    for track in overlay_tracks:
        for clip in sorted(track["clips"], key=lambda c: float(c["start"])):
            cid = clip.get("id", "?")
            dur = float(clip["duration"])
            start = float(clip["start"])
            transform = clip.get("transform") or {}
            scale = float(transform.get("scale", 1.0) or 1.0)
            opacity = float(clip.get("opacity", 1.0) or 1.0)
            is_text = track["type"] == "text"
            fade_in = float(clip.get("fade_in", 0.2 if is_text else 0.0) or 0)
            fade_out = float(clip.get("fade_out", 0.2 if is_text else 0.0) or 0)
            anchor = transform.get("anchor") or ("center" if is_text else "top-left")
            x0 = float(transform.get("x", 0) or 0)
            y0 = float(transform.get("y", 0) or 0)
            if clip.get("keyframes"):
                warnings.append(f"clip {cid}: keyframes are not applied by the timeline renderer; "
                                f"use an HTML scene for keyframed motion")
            idx = next_index
            next_index += 1
            vf: list[str] = []
            if is_text:
                png = temp_dir / f"text-{cid}.png"
                render_text_png(clip.get("text") or {}, png, settings["width"], warnings, cid)
                inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(png)]
                vf.append(f"fps={fps}")
            else:
                src = tlmod.resolve_source(clip, base_dir)
                if track["type"] == "image" or (src and src.suffix.lower() in IMAGE_SUFFIXES):
                    inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src)]
                    vf.append(f"fps={fps}")
                else:
                    speed = tlmod.clip_speed(clip)
                    src_in = tlmod.clip_source_in(clip)
                    inputs += ["-ss", f"{src_in:.3f}", "-t", f"{dur * speed:.3f}", "-i", str(src)]
                    if abs(speed - 1.0) > 1e-6:
                        vf.append(f"setpts=PTS/{speed}")
                    vf.append(f"fps={fps}")
            if abs(scale - 1.0) > 1e-6:
                vf.append(f"scale=iw*{scale}:ih*{scale}")
            vf += build_effect_filters(clip.get("effects"), warnings, cid)
            vf.append("format=rgba")
            if fade_in > 0:
                vf.append(f"fade=t=in:st=0:d={fade_in}:alpha=1")
            if fade_out > 0:
                vf.append(f"fade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out}:alpha=1")
            if opacity < 1.0:
                vf.append(f"colorchannelmixer=aa={opacity}")
            filters.append(f"[{idx}:v]" + ",".join(vf) + f"[ov{idx}]")
            xexpr, yexpr = anchor_xy(anchor, x0, y0)
            filters.append(f"[{chain}][ov{idx}]overlay=x={xexpr}:y={yexpr}:"
                           f"enable='between(t,{start:.3f},{start + dur:.3f})':eof_action=pass[o{idx}]")
            chain = f"o{idx}"
    return inputs, filters, chain, next_index


def add_subtitles_filter(tl: dict, base_dir: Path, temp_dir: Path, filters: list[str],
                         chain: str, warnings: list[str], settings: dict) -> str:
    subs = tl.get("subtitles")
    if not isinstance(subs, dict) or not subs.get("file"):
        return chain
    sub_path = Path(subs["file"]).expanduser()
    if not sub_path.is_absolute():
        sub_path = base_dir / sub_path
    if not sub_path.is_file():
        warnings.append(f"subtitles file not found: {sub_path}")
        return chain
    try:
        import subtitles as submod
        ass_path = temp_dir / "subs.ass"
        submod.convert_to_ass(sub_path, ass_path, subs.get("style") or {},
                              settings["width"], settings["height"])
    except Exception as exc:  # noqa: BLE001 - subtitle problems must not kill the render
        warnings.append(f"subtitles could not be prepared: {exc}")
        return chain
    filters.append(f"[{chain}]subtitles=filename=subs.ass[subs]")
    return "subs"


def render_video_intermediate_file(tl: dict, settings: dict, base_dir: Path, temp_dir: Path,
                                   warnings: list[str]) -> Path:
    tracks = tl["tracks"]
    primary = next((t for t in tracks if t["type"] == "video" and t.get("clips")), None)
    if primary is None:
        primary = next((t for t in tracks if t["type"] != "audio" and t.get("clips")), None)
    if primary is None:
        raise RenderError("timeline needs at least one non-audio clip")
    overlay_tracks = [t for t in tracks
                      if t is not primary and t["type"] != "audio" and t.get("clips")]
    segments = build_primary_segments(tl, primary, settings, base_dir, temp_dir, warnings)
    inputs, filters, chain = chain_segments(segments, settings)
    inputs, filters, chain, _ = add_overlay_clips(
        tl, overlay_tracks, settings, base_dir, temp_dir, warnings,
        inputs, filters, chain, len(segments))
    chain = add_subtitles_filter(tl, base_dir, temp_dir, filters, chain, warnings, settings)
    out = temp_dir / "video.mp4"
    total = tlmod.timeline_duration(tl)
    cmd = inputs + ["-filter_complex", ";".join(filters), "-map", f"[{chain}]",
                    "-t", f"{total:.3f}", "-r", str(settings["fps"]),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                    "-pix_fmt", "yuv420p", str(out)]
    run_ffmpeg(settings["ffmpeg"], cmd, cwd=temp_dir)
    return out


# ---------------------------------------------------------------------------
# Audio assembly
# ---------------------------------------------------------------------------

def build_audio_mix(tl: dict, settings: dict, base_dir: Path, temp_dir: Path,
                    warnings: list[str]) -> Path | None:
    tracks = tl["tracks"]
    total = tlmod.timeline_duration(tl)
    ar = settings["ar"]
    pieces: list[dict] = []
    for track in tracks:
        if track["type"] == "audio":
            for clip in sorted(track["clips"], key=lambda c: float(c["start"])):
                src = tlmod.resolve_source(clip, base_dir)
                if not src or not src.is_file():
                    warnings.append(f"clip {clip.get('id')}: audio source missing; skipped")
                    continue
                if not has_audio_stream(src, settings["ffprobe"]):
                    warnings.append(f"clip {clip.get('id')}: source has no audio stream; skipped")
                    continue
                out = temp_dir / f"audio-{track['id']}-{clip.get('id', 'x')}.wav"
                render_audio_intermediate(clip, src, out, settings, warnings)
                pieces.append({"path": out, "start": float(clip["start"]), "track": track["id"]})
    for track in tracks:
        if track["type"] in ("video", "graphics"):
            for clip in track.get("clips", []):
                if not tlmod.clip_has_audio(clip):
                    continue
                src = tlmod.resolve_source(clip, base_dir)
                if not src or src.suffix.lower() in IMAGE_SUFFIXES:
                    continue
                if not has_audio_stream(src, settings["ffprobe"]):
                    continue
                out = temp_dir / f"audio-{track['id']}-{clip.get('id', 'x')}.wav"
                render_audio_intermediate(clip, src, out, settings, warnings)
                pieces.append({"path": out, "start": float(clip["start"]), "track": track["id"]})
    if not pieces:
        return None
    inputs: list[str] = []
    filters: list[str] = []
    labels: list[str] = []
    for i, piece in enumerate(pieces):
        inputs += ["-i", str(piece["path"])]
        chain = f"[{i}:a]aresample={ar},aformat=sample_fmts=fltp:channel_layouts=stereo"
        delay_ms = int(round(piece["start"] * 1000))
        if delay_ms > 0:
            chain += f",adelay={delay_ms}:all=1"
        chain += f"[a{i}]"
        filters.append(chain)
        labels.append(f"[a{i}]")
    mix_labels = labels
    duck = (tl.get("audio") or {}).get("ducking")
    if isinstance(duck, dict) and duck.get("target_tracks") and duck.get("sidechain_tracks"):
        target_ids = set(duck["target_tracks"])
        side_ids = set(duck["sidechain_tracks"])
        target_labels = [f"[a{i}]" for i, p in enumerate(pieces) if p["track"] in target_ids]
        side_labels = [f"[a{i}]" for i, p in enumerate(pieces) if p["track"] in side_ids]
        rest_labels = [f"[a{i}]" for i, p in enumerate(pieces)
                       if p["track"] not in target_ids and p["track"] not in side_ids]
        if target_labels and side_labels:
            filters.append("".join(target_labels) +
                           f"amix=inputs={len(target_labels)}:normalize=0:dropout_transition=0[duck]")
            filters.append("".join(side_labels) +
                           f"amix=inputs={len(side_labels)}:normalize=0:dropout_transition=0[sc]")
            filters.append(
                f"[duck][sc]sidechaincompress=threshold={duck.get('threshold', 0.05)}:"
                f"ratio={duck.get('ratio', 8)}:attack={duck.get('attack', 20)}:"
                f"release={duck.get('release', 400)}[ducked]")
            mix_labels = ["[ducked]"] + rest_labels
    if len(mix_labels) == 1:
        mix_out = mix_labels[0]
    else:
        filters.append("".join(mix_labels) +
                       f"amix=inputs={len(mix_labels)}:normalize=0:dropout_transition=0[mix]")
        mix_out = "[mix]"
    post: list[str] = []
    master = float((tl.get("audio") or {}).get("master_gain_db", 0) or 0)
    if master:
        post.append(f"volume={master}dB")
    if settings.get("loudnorm") is not None:
        post.append(f"loudnorm=I={settings['loudnorm']}:TP=-1.0:LRA=11")
    post.append(f"atrim=0:{total:.3f}")
    post.append("asetpts=PTS-STARTPTS")
    filters.append(mix_out + ",".join(post) + "[aout]")
    out = temp_dir / "audio.wav"
    cmd = inputs + ["-filter_complex", ";".join(filters), "-map", "[aout]",
                    "-c:a", "pcm_s16le", "-ar", str(ar), "-ac", "2", str(out)]
    run_ffmpeg(settings["ffmpeg"], cmd)
    return out


# ---------------------------------------------------------------------------
# Final encode + verification
# ---------------------------------------------------------------------------

def encode_gif(video_path: Path, out_path: Path, settings: dict) -> None:
    fps, w, h = settings["fps"], settings["width"], settings["height"]
    palette = out_path.with_suffix(".palette.png")
    run_ffmpeg(settings["ffmpeg"], [
        "-i", str(video_path), "-vf",
        f"fps={fps},scale={w}:{h}:flags=lanczos,palettegen=stats_mode=diff", str(palette)])
    run_ffmpeg(settings["ffmpeg"], [
        "-i", str(video_path), "-i", str(palette), "-lavfi",
        f"fps={fps},scale={w}:{h}:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5",
        str(out_path)])
    palette.unlink(missing_ok=True)


def encode_final(video_path: Path, audio_path: Path | None, out_path: Path,
                 settings: dict, total: float) -> None:
    if out_path.suffix.lower() == ".gif" or settings["container"] == "gif":
        encode_gif(video_path, out_path, settings)
        return
    cmd = ["-i", str(video_path)]
    if audio_path:
        cmd += ["-i", str(audio_path)]
    vcodec = settings["vcodec"]
    if vcodec == "libx264":
        cmd += ["-c:v", "libx264", "-crf", str(settings["crf"]),
                "-preset", settings["preset"], "-pix_fmt", settings["pix_fmt"]]
    elif vcodec == "libx265":
        cmd += ["-c:v", "libx265", "-crf", str(settings["crf"]),
                "-preset", settings["preset"], "-pix_fmt", settings["pix_fmt"],
                "-tag:v", "hvc1"]
    elif vcodec == "libvpx-vp9":
        cmd += ["-c:v", "libvpx-vp9", "-crf", str(settings["crf"]), "-b:v", "0",
                "-pix_fmt", settings["pix_fmt"], "-row-mt", "1"]
    elif vcodec == "prores_ks":
        cmd += ["-c:v", "prores_ks", "-profile:v", str(settings.get("vprofile") or "3"),
                "-pix_fmt", settings["pix_fmt"]]
    else:
        cmd += ["-c:v", vcodec, "-pix_fmt", settings["pix_fmt"]]
    if audio_path:
        acodec = settings["acodec"]
        if acodec == "aac":
            cmd += ["-c:a", "aac", "-b:a", settings["abitrate"], "-ar", str(settings["ar"])]
        elif acodec == "libopus":
            cmd += ["-c:a", "libopus", "-b:a", settings["abitrate"], "-ar", str(settings["ar"])]
        elif acodec == "pcm_s16le":
            cmd += ["-c:a", "pcm_s16le", "-ar", str(settings["ar"])]
        else:
            cmd += ["-c:a", acodec]
    if settings.get("faststart") and settings["container"] == "mp4":
        cmd += ["-movflags", "+faststart"]
    cmd += ["-t", f"{total:.3f}", str(out_path)]
    run_ffmpeg(settings["ffmpeg"], cmd)


def verify_output(path: Path, settings: dict, total: float, ffprobe: str) -> dict:
    probe = probe_media(path, ffprobe)
    if not probe:
        return {"ok": False, "issues": ["ffprobe could not read the output file"]}
    streams = probe.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = probe.get("format", {})
    dur = float(fmt.get("duration", 0) or 0)
    issues: list[str] = []
    if not v:
        issues.append("no video stream in output")
    else:
        if v.get("width") != settings["width"] or v.get("height") != settings["height"]:
            issues.append(f"size {v.get('width')}x{v.get('height')} != "
                          f"{settings['width']}x{settings['height']}")
    if abs(dur - total) > 0.2:
        issues.append(f"duration {dur:.2f}s differs from timeline {total:.2f}s")
    return {
        "ok": not issues,
        "issues": issues,
        "duration": round(dur, 3),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "video": {
            "codec": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"),
            "pix_fmt": v.get("pix_fmt"), "fps": v.get("avg_frame_rate"),
        } if v else None,
        "audio": {
            "codec": a.get("codec_name"), "channels": a.get("channels"),
            "sample_rate": a.get("sample_rate"),
        } if a else None,
    }


# ---------------------------------------------------------------------------
# QA artifacts
# ---------------------------------------------------------------------------

def write_qa_artifacts(out_path: Path, total: float, settings: dict, args: argparse.Namespace,
                       warnings: list[str]) -> dict:
    artifacts: dict = {}
    try:
        import media_analyze as ma
    except ImportError:
        warnings.append("media_analyze.py not importable; QA artifacts skipped")
        return artifacts
    if args.contact_sheet:
        sheet = Path(args.contact_sheet).expanduser()
        labels = ma.make_contact_sheet(out_path, total, sheet, settings["ffmpeg"], samples=8)
        if labels:
            artifacts["contact_sheet"] = str(sheet.resolve())
    if args.key_frames:
        kdir = Path(args.key_frames).expanduser()
        kdir.mkdir(parents=True, exist_ok=True)
        times = [0.0, total * 0.25, total * 0.5, total * 0.75, max(0.0, total - 0.05)]
        if args.key_times:
            try:
                times = [float(x) for x in args.key_times.split(",") if x.strip()]
            except ValueError:
                warnings.append("--key-times could not be parsed; using default times")
        saved = []
        for t in times:
            img = ma.extract_frame(out_path, min(t, max(0.0, total - 0.01)), settings["ffmpeg"])
            if img is None:
                continue
            kp = kdir / f"key-{t:06.2f}s.png"
            img.save(kp)
            saved.append(str(kp.resolve()))
        artifacts["key_frames"] = saved
    if args.png_sequence:
        seq_dir = Path(args.png_sequence).expanduser()
        seq_dir.mkdir(parents=True, exist_ok=True)
        run_ffmpeg(settings["ffmpeg"], [
            "-i", str(out_path), "-vsync", "0", str(seq_dir / "frame-%05d.png")])
        artifacts["png_sequence"] = str(seq_dir.resolve())
    return artifacts


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def render(tl: dict, tl_path: Path, args: argparse.Namespace) -> dict:
    started = time.time()
    profiles = load_profiles()
    settings = resolve_settings(tl, args, profiles)
    settings["ffmpeg"] = args.ffmpeg
    settings["ffprobe"] = args.ffprobe
    base_dir = tl_path.resolve().parent
    total = tlmod.timeline_duration(tl)
    if total <= 0:
        raise RenderError("timeline duration is 0; add at least one clip")
    warnings: list[str] = []
    temp_root = Path(args.temp_dir).expanduser() if args.temp_dir else None
    if temp_root:
        temp_root.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="c2v-timeline-", dir=str(temp_root) if temp_root else None))
    try:
        t0 = time.time()
        video_path = render_video_intermediate_file(tl, settings, base_dir, temp_dir, warnings)
        video_s = round(time.time() - t0, 2)
        t0 = time.time()
        audio_path = build_audio_mix(tl, settings, base_dir, temp_dir, warnings)
        audio_s = round(time.time() - t0, 2)
        out_path = Path(args.out).expanduser()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        encode_final(video_path, audio_path, out_path, settings, total)
        encode_s = round(time.time() - t0, 2)
        verification = verify_output(out_path, settings, total, args.ffprobe)
        artifacts = write_qa_artifacts(out_path, total, settings, args, warnings)
        return {
            "version": VERSION,
            "timeline": str(tl_path.resolve()),
            "output": str(out_path.resolve()),
            "settings": {k: v for k, v in settings.items() if k not in ("ffmpeg", "ffprobe")},
            "timeline_duration": round(total, 3),
            "timings": {"video_s": video_s, "audio_s": audio_s, "encode_s": encode_s,
                        "total_s": round(time.time() - started, 2)},
            "verification": verification,
            "artifacts": artifacts,
            "warnings": warnings,
        }
    finally:
        if args.keep_temp:
            print(f"[code2vid] intermediates kept in {temp_dir}")
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    tl_path = Path(args.timeline).expanduser()
    try:
        tl = tlmod.load_timeline(tl_path)
    except tlmod.TimelineError as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 2
    issues = tlmod.validate_timeline(tl, tl_path.resolve().parent, check_files=True)
    errors = [i for i in issues if i["level"] == "error"]
    if errors:
        for issue in errors:
            print(f"[code2vid] ERROR {issue['code']}: {issue['message']}", file=sys.stderr)
        print("[code2vid] HINT: run scripts/timeline.py validate <timeline> for the full report",
              file=sys.stderr)
        return 1
    try:
        report = render(tl, tl_path, args)
    except (RenderError, tlmod.TimelineError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 1
    if args.metadata:
        meta_path = Path(args.metadata).expanduser()
        meta_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(report, indent=2))
    elif not args.quiet:
        v = report["verification"]
        print(f"[code2vid] timeline render -> {report['output']}")
        if v.get("video"):
            print(f"  video: {v['video']['width']}x{v['video']['height']} {v['video']['codec']} "
                  f"{v['video']['pix_fmt']}, {v['duration']}s, {v['size_bytes'] / 1024:.0f} KB")
        if v.get("audio"):
            print(f"  audio: {v['audio']['codec']} {v['audio']['channels']}ch "
                  f"{v['audio']['sample_rate']} Hz")
        print(f"  timings: video {report['timings']['video_s']}s, "
              f"audio {report['timings']['audio_s']}s, encode {report['timings']['encode_s']}s")
        for w in report["warnings"]:
            print(f"  WARN: {w}")
        if not v.get("ok"):
            for issue in v.get("issues", []):
                print(f"  VERIFY ISSUE: {issue}")
    return 0 if report["verification"].get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())











