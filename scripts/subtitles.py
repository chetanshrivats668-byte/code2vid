#!/usr/bin/env python
"""code2vid subtitles: parse, validate, shift, rescale and convert SRT/VTT to ASS.

Used by render_timeline.py for burned-in captions and usable standalone:

  subtitles.py validate subs.srt [--json]
  subtitles.py convert subs.srt --out subs.ass [--width 1920 --height 1080] [--style JSON]
  subtitles.py shift subs.srt --offset 0.5 --out shifted.srt
  subtitles.py rescale subs.srt --factor 1.25 --out rescaled.srt
  subtitles.py to-vtt subs.srt --out subs.vtt
  subtitles.py to-srt subs.vtt --out subs.srt

Validation checks: end <= start, overlapping cues, duration < 0.7 s or > 7 s,
reading speed > 20 chars/s, lines longer than 42 chars, more than 2 lines,
empty cues. These are editing heuristics (Netflix-style adult caption limits),
not hard platform rules.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SRT_TIME = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")
VTT_TIME = re.compile(
    r"(?:(\d{1,2}):)?(\d{2}):(\d{2})\.(\d{3})\s*-->\s*(?:(\d{1,2}):)?(\d{2}):(\d{2})\.(\d{3})")

MAX_CPS = 20.0
MIN_DURATION = 0.7
MAX_DURATION = 7.0
MAX_LINE_CHARS = 42
MAX_LINES = 2


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="subtitles.py",
        description="Parse, validate and convert SRT/VTT subtitles (ASS for burn-in).",
    )
    sub = p.add_subparsers(dest="command", required=True)
    pv = sub.add_parser("validate", help="Validate a subtitle file.")
    pv.add_argument("file")
    pv.add_argument("--json", action="store_true")
    pc = sub.add_parser("convert", help="Convert SRT/VTT to styled ASS.")
    pc.add_argument("file")
    pc.add_argument("--out", required=True)
    pc.add_argument("--width", type=int, default=1920)
    pc.add_argument("--height", type=int, default=1080)
    pc.add_argument("--style", default=None, help="JSON style overrides.")
    ps = sub.add_parser("shift", help="Shift all cue times by an offset in seconds.")
    ps.add_argument("file")
    ps.add_argument("--offset", type=float, required=True)
    ps.add_argument("--out", required=True)
    pr = sub.add_parser("rescale", help="Scale all cue times by a factor.")
    pr.add_argument("file")
    pr.add_argument("--factor", type=float, required=True)
    pr.add_argument("--out", required=True)
    pvtt = sub.add_parser("to-vtt", help="Convert to WebVTT.")
    pvtt.add_argument("file")
    pvtt.add_argument("--out", required=True)
    psrt = sub.add_parser("to-srt", help="Convert to SRT.")
    psrt.add_argument("file")
    psrt.add_argument("--out", required=True)
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _ms(h: str | None, m: str, s: str, frac: str) -> float:
    return int(h or 0) * 3600 + int(m) * 60 + int(s) + int(frac.ljust(3, "0")[:3]) / 1000


def parse_srt(text: str) -> list[dict]:
    cues: list[dict] = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        time_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if time_idx is None:
            continue
        m = SRT_TIME.search(lines[time_idx])
        if not m:
            continue
        start = _ms(m.group(1), m.group(2), m.group(3), m.group(4))
        end = _ms(m.group(5), m.group(6), m.group(7), m.group(8))
        body = "\n".join(lines[time_idx + 1:]).strip()
        cues.append({"start": round(start, 3), "end": round(end, 3), "text": body})
    return cues


def parse_vtt(text: str) -> list[dict]:
    cues: list[dict] = []
    body = text.replace("\r\n", "\n")
    body = re.sub(r"^WEBVTT[^\n]*\n", "", body)
    blocks = re.split(r"\n\s*\n", body.strip())
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        time_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if time_idx is None:
            continue
        m = VTT_TIME.search(lines[time_idx])
        if not m:
            continue
        start = _ms(m.group(1), m.group(2), m.group(3), m.group(4))
        end = _ms(m.group(5), m.group(6), m.group(7), m.group(8))
        text_lines = [re.sub(r"<[^>]+>", "", ln) for ln in lines[time_idx + 1:]]
        cues.append({"start": round(start, 3), "end": round(end, 3),
                     "text": "\n".join(text_lines).strip()})
    return cues


def parse_subtitles(path: str | Path) -> list[dict]:
    p = Path(path).expanduser()
    if not p.is_file():
        raise FileNotFoundError(f"subtitle file not found: {p}")
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    if p.suffix.lower() == ".vtt" or text.lstrip().startswith("WEBVTT"):
        return parse_vtt(text)
    return parse_srt(text)


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

def _srt_time(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _vtt_time(t: float) -> str:
    return _srt_time(t).replace(",", ".")


def _ass_time(t: float) -> str:
    cs = int(round(max(0.0, t) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def format_srt(cues: list[dict]) -> str:
    out = []
    for i, cue in enumerate(cues, 1):
        out.append(f"{i}\n{_srt_time(cue['start'])} --> {_srt_time(cue['end'])}\n{cue['text']}\n")
    return "\n".join(out)


def format_vtt(cues: list[dict]) -> str:
    out = ["WEBVTT", ""]
    for cue in cues:
        out.append(f"{_vtt_time(cue['start'])} --> {_vtt_time(cue['end'])}\n{cue['text']}\n")
    return "\n".join(out)


def _ass_color(value: str | None, default: str = "#ffffff") -> str:
    v = (value or default).strip().lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    if len(v) != 6:
        v = default.lstrip("#")
    r, g, b = v[0:2], v[2:4], v[4:6]
    return f"&H00{b}{g}{r}".upper()


ASS_ALIGN = {"bottom": 2, "middle": 5, "center": 5, "top": 8}


def write_ass(cues: list[dict], out_path: Path, style: dict | None = None,
              width: int = 1920, height: int = 1080) -> Path:
    """Write cues as an ASS file with one Default style sized for the canvas."""
    s = style or {}
    font = s.get("font", "Segoe UI")
    size = int(s.get("size", max(18, round(height * 0.045))))
    primary = _ass_color(s.get("color"), "#ffffff")
    outline_color = _ass_color(s.get("outline_color"), "#000000")
    back_color = _ass_color(s.get("box_color"), "#000000")
    outline = float(s.get("outline", 2))
    shadow = float(s.get("shadow", 0))
    bold = -1 if s.get("bold", True) else 0
    italic = -1 if s.get("italic", False) else 0
    border_style = 3 if s.get("box", False) else 1
    alignment = ASS_ALIGN.get(str(s.get("alignment", "bottom")).lower(), 2)
    margin_v = int(s.get("margin_v", round(height * 0.08)))
    margin_h = int(s.get("margin_h", round(width * 0.05)))
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{font},{size},{primary},{primary},{outline_color},{back_color},"
        f"{bold},{italic},0,0,100,100,0,0,{border_style},{outline},{shadow},{alignment},"
        f"{margin_h},{margin_h},{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for cue in cues:
        text = cue["text"].replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{_ass_time(cue['start'])},{_ass_time(cue['end'])},"
                     f"Default,,0,0,0,,{text}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def convert_to_ass(src_path: str | Path, out_path: str | Path, style: dict | None = None,
                   width: int = 1920, height: int = 1080) -> Path:
    cues = parse_subtitles(src_path)
    return write_ass(cues, Path(out_path), style, width, height)


# ---------------------------------------------------------------------------
# Validation and transforms
# ---------------------------------------------------------------------------

def validate_cues(cues: list[dict]) -> list[dict]:
    """Return issues: {level, code, message, cue}."""
    issues: list[dict] = []

    def add(level: str, code: str, message: str, cue: int) -> None:
        issues.append({"level": level, "code": code, "message": message, "cue": cue})

    if not cues:
        add("error", "E_EMPTY", "no cues found in the subtitle file", 0)
        return issues
    prev_end = -1.0
    for i, cue in enumerate(cues, 1):
        start, end, text = cue["start"], cue["end"], cue["text"]
        if end <= start:
            add("error", "E_TIME_ORDER", f"cue {i}: end ({end}s) must be after start ({start}s)", i)
            continue
        if start < prev_end - 1e-6:
            add("warning", "W_OVERLAP", f"cue {i}: starts at {start}s before cue {i - 1} ends "
                f"at {prev_end}s", i)
        prev_end = max(prev_end, end)
        dur = end - start
        if dur < MIN_DURATION:
            add("warning", "W_TOO_SHORT", f"cue {i}: {dur:.2f}s is shorter than {MIN_DURATION}s", i)
        if dur > MAX_DURATION:
            add("warning", "W_TOO_LONG", f"cue {i}: {dur:.2f}s is longer than {MAX_DURATION}s", i)
        plain = re.sub(r"<[^>]+>", "", text).strip()
        if not plain:
            add("error", "E_EMPTY_TEXT", f"cue {i}: empty text", i)
            continue
        lines = plain.split("\n")
        if len(lines) > MAX_LINES:
            add("warning", "W_TOO_MANY_LINES",
                f"cue {i}: {len(lines)} lines (max {MAX_LINES})", i)
        for ln in lines:
            if len(ln) > MAX_LINE_CHARS:
                add("warning", "W_LINE_LENGTH",
                    f"cue {i}: line of {len(ln)} chars exceeds {MAX_LINE_CHARS}", i)
        cps = len(plain.replace("\n", " ")) / dur
        if cps > MAX_CPS:
            add("warning", "W_READING_SPEED",
                f"cue {i}: {cps:.1f} chars/s exceeds {MAX_CPS} (hard to read)", i)
    return issues


def shift_cues(cues: list[dict], offset: float) -> list[dict]:
    return [{"start": round(max(0.0, c["start"] + offset), 3),
             "end": round(max(0.0, c["end"] + offset), 3), "text": c["text"]} for c in cues]


def rescale_cues(cues: list[dict], factor: float) -> list[dict]:
    if factor <= 0:
        raise ValueError("factor must be > 0")
    return [{"start": round(c["start"] * factor, 3), "end": round(c["end"] * factor, 3),
             "text": c["text"]} for c in cues]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        cues = parse_subtitles(args.file)
        if args.command == "validate":
            issues = validate_cues(cues)
            errors = [i for i in issues if i["level"] == "error"]
            if args.json:
                print(json.dumps({"ok": not errors, "cues": len(cues), "issues": issues}, indent=2))
            else:
                for issue in issues:
                    print(f"[code2vid] {issue['level'].upper()} {issue['code']}: {issue['message']}")
                if not issues:
                    print(f"[code2vid] subtitles valid ({len(cues)} cue(s))")
            return 1 if errors else 0
        if args.command == "convert":
            style = json.loads(args.style) if args.style else {}
            out = write_ass(cues, Path(args.out).expanduser(), style, args.width, args.height)
            print(f"[code2vid] ASS -> {out.resolve()} ({len(cues)} cue(s))")
            return 0
        if args.command == "shift":
            out = Path(args.out).expanduser()
            out.write_text(format_srt(shift_cues(cues, args.offset)), encoding="utf-8")
            print(f"[code2vid] shifted subtitles -> {out.resolve()}")
            return 0
        if args.command == "rescale":
            out = Path(args.out).expanduser()
            out.write_text(format_srt(rescale_cues(cues, args.factor)), encoding="utf-8")
            print(f"[code2vid] rescaled subtitles -> {out.resolve()}")
            return 0
        if args.command == "to-vtt":
            out = Path(args.out).expanduser()
            out.write_text(format_vtt(cues), encoding="utf-8")
            print(f"[code2vid] VTT -> {out.resolve()}")
            return 0
        if args.command == "to-srt":
            out = Path(args.out).expanduser()
            out.write_text(format_srt(cues), encoding="utf-8")
            print(f"[code2vid] SRT -> {out.resolve()}")
            return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


