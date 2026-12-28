#!/usr/bin/env python
"""code2vid timeline engine: JSON project representation for multi-track video editing.

A timeline is a JSON document describing tracks (video, audio, image, text, graphics)
and clips. All times are seconds; frame math uses the timeline fps.

Schema (version 1):
{
  "version": 1,
  "name": "project",
  "width": 1920, "height": 1080, "fps": 30,
  "duration": 12.0,                 # optional; derived from clips when omitted
  "background": "#000000",
  "tracks": [
    {"id": "v1", "type": "video", "name": "Main", "clips": [ ... ]},
    {"id": "a1", "type": "audio", "name": "Music", "clips": [ ... ]}
  ],
  "audio": {"master_gain_db": 0, "loudnorm": {"target_lufs": -14, "true_peak": -1.0}},
  "subtitles": {"file": "subs.srt", "style": {...}},
  "export": {"profile": "youtube-1080p"}
}

Clip fields (all optional except start/duration):
  id, source, start, duration, in (source in-point), speed, opacity,
  transform {x, y, scale, rotate}, fit (cover|contain|stretch), effects [...],
  audio {gain_db, fade_in, fade_out, mute}, keyframes [...],
  transition_in {type, duration}, transition_out {type, duration},
  text {content, font, size, color, ...}, label

Transition model: a clip's transition_in {type, duration} runs from clip.start to
clip.start + duration. The previous clip on the same track must supply `duration`
seconds of source handle beyond its out-point (the renderer extends it and warns
when the handle is short). Clips never overlap in the JSON.

CLI:
  timeline.py new --out project.json [--width 1920 --height 1080 --fps 30]
  timeline.py validate project.json
  timeline.py info project.json
  timeline.py trim project.json --clip c1 [--start S] [--duration D] [--in I] [--out project.json]
  timeline.py split project.json --clip c1 --at 2.0 [--out project.json]
  timeline.py move project.json --clip c1 --start 3.0 [--out project.json]
  timeline.py duplicate project.json --clip c1 [--start 5.0] [--out project.json]
  timeline.py speed project.json --clip c1 --speed 1.5 [--out project.json]
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

VERSION = 1
TRACK_TYPES = ("video", "audio", "image", "text", "graphics")
FIT_MODES = ("cover", "contain", "stretch")
SPEED_MIN, SPEED_MAX = 0.1, 10.0
TRANSITION_TYPES = (
    "crossfade", "fade", "fadeblack", "fadewhite", "wipeleft", "wiperight",
    "wipeup", "wipedown", "slideleft", "slideright", "slideup", "slidedown",
    "circleopen", "circleclose", "radial", "smoothleft", "smoothright",
    "smoothup", "smoothdown", "pixelize", "dissolve", "hblur", "zoomin",
)


class TimelineError(ValueError):
    """Raised for invalid timeline documents or operations."""


# ---------------------------------------------------------------------------
# Frame / time math
# ---------------------------------------------------------------------------

def frame_to_time(frame: int, fps: float) -> float:
    return frame / fps


def time_to_frame(t: float, fps: float) -> int:
    return int(round(t * fps))


def snap_to_frame(t: float, fps: float) -> float:
    return round(t * fps) / fps


def timecode(t: float, fps: float) -> str:
    """HH:MM:SS:FF timecode for a time in seconds."""
    if t < 0:
        t = 0.0
    total_frames = time_to_frame(t, fps)
    fps_i = int(round(fps))
    frames = total_frames % fps_i
    seconds = total_frames // fps_i
    return f"{seconds // 3600:02d}:{(seconds // 60) % 60:02d}:{seconds % 60:02d}:{frames:02d}"


# ---------------------------------------------------------------------------
# Clip helpers
# ---------------------------------------------------------------------------

def clip_end(clip: dict) -> float:
    return float(clip["start"]) + float(clip["duration"])


def clip_speed(clip: dict) -> float:
    return float(clip.get("speed", 1.0))


def clip_source_in(clip: dict) -> float:
    return float(clip.get("in", 0.0))


def clip_source_out(clip: dict) -> float:
    """Source time consumed at the clip's out-point (in-point + duration * speed)."""
    return clip_source_in(clip) + float(clip["duration"]) * clip_speed(clip)


def clip_has_audio(clip: dict) -> bool:
    audio = clip.get("audio") or {}
    return not audio.get("mute", False)


def timeline_duration(tl: dict) -> float:
    """Timeline length: explicit duration, else the latest clip end."""
    ends = [clip_end(c) for tr in tl.get("tracks", []) for c in tr.get("clips", [])]
    derived = max(ends) if ends else 0.0
    explicit = tl.get("duration")
    if explicit is None:
        return derived
    return max(float(explicit), derived)


def resolve_source(clip: dict, base_dir: Path | None = None) -> Path | None:
    """Resolve a clip's source path relative to the timeline directory."""
    src = clip.get("source")
    if not src:
        return None
    path = Path(src).expanduser()
    if not path.is_absolute() and base_dir is not None:
        path = base_dir / path
    return path


def find_clip(tl: dict, clip_id: str) -> tuple[dict, dict]:
    """Return (track, clip) for a clip id, or raise TimelineError."""
    for track in tl.get("tracks", []):
        for clip in track.get("clips", []):
            if clip.get("id") == clip_id:
                return track, clip
    raise TimelineError(f"clip id not found: {clip_id}")


def _next_clip_id(tl: dict) -> str:
    used = {c.get("id") for tr in tl.get("tracks", []) for c in tr.get("clips", [])}
    n = 1
    while f"c{n}" in used:
        n += 1
    return f"c{n}"


# ---------------------------------------------------------------------------
# Document I/O
# ---------------------------------------------------------------------------

def load_timeline(path: str | Path) -> dict:
    p = Path(path).expanduser()
    if not p.is_file():
        raise TimelineError(f"timeline file not found: {p}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TimelineError(f"timeline is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise TimelineError("timeline root must be a JSON object")
    return data


def save_timeline(tl: dict, path: str | Path) -> Path:
    p = Path(path).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(tl, indent=2) + "\n", encoding="utf-8")
    return p


def new_timeline(width: int = 1920, height: int = 1080, fps: float = 30,
                 name: str = "project") -> dict:
    return {
        "version": VERSION,
        "name": name,
        "width": width,
        "height": height,
        "fps": fps,
        "background": "#000000",
        "tracks": [
            {"id": "v1", "type": "video", "name": "Video 1", "clips": []},
            {"id": "a1", "type": "audio", "name": "Audio 1", "clips": []},
        ],
        "audio": {"master_gain_db": 0},
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_timeline(tl: dict, base_dir: Path | None = None,
                      check_files: bool = True) -> list[dict]:
    """Return a list of issues: {level: 'error'|'warning', code, message, clip?}."""
    issues: list[dict] = []

    def err(code: str, message: str, clip: str | None = None) -> None:
        issues.append({"level": "error", "code": code, "message": message, "clip": clip})

    def warn(code: str, message: str, clip: str | None = None) -> None:
        issues.append({"level": "warning", "code": code, "message": message, "clip": clip})

    if not isinstance(tl, dict):
        err("E_SCHEMA", "timeline root must be a JSON object")
        return issues
    if tl.get("version") != VERSION:
        err("E_VERSION", f"unsupported timeline version: {tl.get('version')!r} (expected {VERSION})")
    width, height = tl.get("width"), tl.get("height")
    if not isinstance(width, int) or not isinstance(height, int) or width <= 0 or height <= 0:
        err("E_SIZE", "width and height must be positive integers")
    elif width % 2 or height % 2:
        warn("W_ODD_SIZE", "odd width/height will be rounded down for video encoding")
    fps = tl.get("fps", 30)
    if not isinstance(fps, (int, float)) or not 1 <= fps <= 240:
        err("E_FPS", "fps must be a number between 1 and 240")
    tracks = tl.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        err("E_TRACKS", "tracks must be a non-empty list")
        return issues

    seen_track_ids: set[str] = set()
    seen_clip_ids: set[str] = set()
    for ti, track in enumerate(tracks):
        if not isinstance(track, dict):
            err("E_TRACK", f"track #{ti} is not an object")
            continue
        tid = track.get("id") or f"track{ti}"
        if tid in seen_track_ids:
            err("E_TRACK_ID", f"duplicate track id: {tid}")
        seen_track_ids.add(tid)
        ttype = track.get("type")
        if ttype not in TRACK_TYPES:
            err("E_TRACK_TYPE", f"track {tid}: unknown type {ttype!r} (expected one of {TRACK_TYPES})")
        clips = track.get("clips", [])
        if not isinstance(clips, list):
            err("E_CLIPS", f"track {tid}: clips must be a list")
            continue
        ordered = sorted(clips, key=lambda c: float(c.get("start", 0)) if isinstance(c, dict) else 0)
        prev: dict | None = None
        for ci, clip in enumerate(ordered):
            if not isinstance(clip, dict):
                err("E_CLIP", f"track {tid}: clip #{ci} is not an object")
                continue
            cid = clip.get("id") or f"{tid}-{ci}"
            if cid in seen_clip_ids:
                err("E_CLIP_ID", f"duplicate clip id: {cid}", cid)
            seen_clip_ids.add(cid)
            start, dur = clip.get("start"), clip.get("duration")
            if not isinstance(start, (int, float)) or start < 0:
                err("E_START", f"clip {cid}: start must be a number >= 0", cid)
                continue
            if not isinstance(dur, (int, float)) or dur <= 0:
                err("E_DURATION", f"clip {cid}: duration must be a number > 0", cid)
                continue
            _validate_clip_fields(clip, cid, ttype, base_dir, check_files, err)
            prev = _validate_transitions(clip, cid, dur, prev, err, warn)
    _validate_audio_tail(tracks, warn)
    return issues


def _validate_clip_fields(clip: dict, cid: str, ttype: str | None, base_dir: Path | None,
                          check_files: bool, err) -> None:
    speed = clip.get("speed", 1.0)
    if not isinstance(speed, (int, float)) or not SPEED_MIN <= speed <= SPEED_MAX:
        err("E_SPEED", f"clip {cid}: speed must be between {SPEED_MIN} and {SPEED_MAX}", cid)
    opacity = clip.get("opacity", 1.0)
    if not isinstance(opacity, (int, float)) or not 0 <= opacity <= 1:
        err("E_OPACITY", f"clip {cid}: opacity must be between 0 and 1", cid)
    if clip.get("in", 0) < 0:
        err("E_IN", f"clip {cid}: in-point must be >= 0", cid)
    if clip.get("fit", "cover") not in FIT_MODES:
        err("E_FIT", f"clip {cid}: fit must be one of {FIT_MODES}", cid)
    if ttype == "text":
        text = clip.get("text")
        if not isinstance(text, dict) or not str(text.get("content", "")).strip():
            err("E_TEXT", f"clip {cid}: text clips need text.content", cid)
    elif ttype in ("video", "image", "graphics", "audio"):
        if not clip.get("source"):
            err("E_SOURCE", f"clip {cid}: {ttype} clips need a source path", cid)
        elif check_files:
            src = resolve_source(clip, base_dir)
            if src is not None and not src.is_file():
                err("E_MISSING_SOURCE", f"clip {cid}: source not found: {src}", cid)


def _validate_transitions(clip: dict, cid: str, dur: float, prev: dict | None,
                          err, warn) -> dict:
    for key in ("transition_in", "transition_out"):
        tr = clip.get(key)
        if tr is None:
            continue
        if not isinstance(tr, dict):
            err("E_TRANSITION", f"clip {cid}: {key} must be an object", cid)
            continue
        tname = tr.get("type", "crossfade")
        if tname not in TRANSITION_TYPES:
            err("E_TRANSITION_TYPE",
                f"clip {cid}: unknown transition {tname!r} (see TRANSITION_TYPES)", cid)
        tdur = tr.get("duration", 0.5)
        if not isinstance(tdur, (int, float)) or tdur <= 0:
            err("E_TRANSITION_DUR", f"clip {cid}: {key}.duration must be > 0", cid)
        elif tdur > dur:
            err("E_TRANSITION_DUR",
                f"clip {cid}: {key}.duration ({tdur}s) exceeds clip duration ({dur}s)", cid)
    if prev is not None:
        prev_end = clip_end(prev)
        start = float(clip["start"])
        if start < prev_end - 1e-6:
            err("E_OVERLAP",
                f"clip {cid} starts at {start:.3f}s but previous clip {prev.get('id')} "
                f"ends at {prev_end:.3f}s (clips must not overlap; use transition_in)", cid)
        else:
            tr_in = clip.get("transition_in")
            if isinstance(tr_in, dict):
                tdur = float(tr_in.get("duration", 0.5))
                if tdur > float(prev.get("duration", 0)) + 1e-6:
                    warn("W_TRANSITION_HANDLE",
                         f"clip {cid}: transition_in ({tdur}s) is longer than the previous "
                         f"clip {prev.get('id')} ({prev.get('duration')}s); the renderer will clamp",
                         cid)
    return clip


def _validate_audio_tail(tracks: list, warn) -> None:
    video_ends = [clip_end(c) for tr in tracks if isinstance(tr, dict) and tr.get("type") != "audio"
                  for c in tr.get("clips", []) if isinstance(c, dict) and "start" in c and "duration" in c]
    audio_ends = [clip_end(c) for tr in tracks if isinstance(tr, dict) and tr.get("type") == "audio"
                  for c in tr.get("clips", []) if isinstance(c, dict) and "start" in c and "duration" in c]
    if video_ends and audio_ends:
        v_end, a_end = max(video_ends), max(audio_ends)
        if a_end > v_end + 0.05:
            warn("W_AUDIO_TAIL",
                 f"audio extends {a_end - v_end:.2f}s past the last video clip; it will be trimmed "
                 f"to the timeline duration unless duration is set explicitly")


def has_errors(issues: list[dict]) -> bool:
    return any(i["level"] == "error" for i in issues)


# ---------------------------------------------------------------------------
# Editing operations (pure: return modified copies)
# ---------------------------------------------------------------------------

def trim_clip(clip: dict, new_start: float | None = None, new_duration: float | None = None,
              new_in: float | None = None) -> dict:
    """Trim a clip. Changing the in-point keeps the timeline position unless new_start is given."""
    out = copy.deepcopy(clip)
    if new_in is not None:
        if new_in < 0:
            raise TimelineError("in-point must be >= 0")
        out["in"] = float(new_in)
    if new_start is not None:
        if new_start < 0:
            raise TimelineError("start must be >= 0")
        out["start"] = float(new_start)
    if new_duration is not None:
        if new_duration <= 0:
            raise TimelineError("duration must be > 0")
        out["duration"] = float(new_duration)
    return out


def split_clip(clip: dict, at: float) -> tuple[dict, dict]:
    """Split a clip at a timeline time `at`. Returns (left, right)."""
    start, dur = float(clip["start"]), float(clip["duration"])
    if not start < at < start + dur:
        raise TimelineError(f"split time {at}s is outside clip {clip.get('id')} "
                            f"({start}s..{start + dur}s)")
    left = copy.deepcopy(clip)
    right = copy.deepcopy(clip)
    left_dur = at - start
    right_dur = dur - left_dur
    left["duration"] = round(left_dur, 6)
    right["start"] = round(at, 6)
    right["duration"] = round(right_dur, 6)
    right["in"] = round(clip_source_in(clip) + left_dur * clip_speed(clip), 6)
    right["id"] = f"{clip.get('id', 'c')}b"
    right.pop("transition_in", None)
    if isinstance(right.get("audio"), dict):
        right["audio"] = dict(right["audio"])
        right["audio"].pop("fade_in", None)
    left.pop("transition_out", None)
    if isinstance(left.get("audio"), dict):
        left["audio"] = dict(left["audio"])
        left["audio"].pop("fade_out", None)
    return left, right


def duplicate_clip(clip: dict, new_start: float | None = None) -> dict:
    out = copy.deepcopy(clip)
    out["id"] = f"{clip.get('id', 'c')}-copy"
    if new_start is not None:
        if new_start < 0:
            raise TimelineError("start must be >= 0")
        out["start"] = float(new_start)
    else:
        out["start"] = round(clip_end(clip), 6)
    return out


def move_clip(clip: dict, new_start: float) -> dict:
    if new_start < 0:
        raise TimelineError("start must be >= 0")
    out = copy.deepcopy(clip)
    out["start"] = float(new_start)
    return out


def set_speed(clip: dict, speed: float) -> dict:
    """Change playback speed, keeping the same source range (timeline duration scales)."""
    if not SPEED_MIN <= speed <= SPEED_MAX:
        raise TimelineError(f"speed must be between {SPEED_MIN} and {SPEED_MAX}")
    out = copy.deepcopy(clip)
    old_speed = clip_speed(clip)
    source_span = float(clip["duration"]) * old_speed
    out["speed"] = float(speed)
    out["duration"] = round(source_span / speed, 6)
    return out


# ---------------------------------------------------------------------------
# Description
# ---------------------------------------------------------------------------

def describe_timeline(tl: dict) -> str:
    fps = tl.get("fps", 30)
    dur = timeline_duration(tl)
    lines = [
        f"{tl.get('name', 'timeline')}: {tl.get('width')}x{tl.get('height')} @ {fps} fps, "
        f"{dur:.2f}s ({timecode(dur, fps)})",
    ]
    for track in tl.get("tracks", []):
        clips = track.get("clips", [])
        lines.append(f"  [{track.get('id')}] {track.get('type')} '{track.get('name', '')}' "
                     f"- {len(clips)} clip(s)")
        for clip in sorted(clips, key=lambda c: float(c.get("start", 0))):
            label = clip.get("label") or clip.get("source") or (clip.get("text") or {}).get("content", "")
            label = str(label).replace("\n", " ")[:48]
            tr_in = clip.get("transition_in")
            tr_note = f" <-{tr_in.get('type', 'crossfade')} {tr_in.get('duration', 0.5)}s" if tr_in else ""
            lines.append(
                f"    {clip.get('id', '?'):<8} {float(clip['start']):7.2f}s +{float(clip['duration']):5.2f}s "
                f"in={clip.get('in', 0):5.2f}s x{clip.get('speed', 1)}  {label}{tr_note}"
            )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="timeline.py",
        description="Create, validate and edit code2vid timeline JSON projects.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new", help="Write a new empty timeline project.")
    p_new.add_argument("--out", required=True, help="Output timeline JSON path.")
    p_new.add_argument("--width", type=int, default=1920)
    p_new.add_argument("--height", type=int, default=1080)
    p_new.add_argument("--fps", type=float, default=30)
    p_new.add_argument("--name", default="project")

    p_val = sub.add_parser("validate", help="Validate a timeline JSON file.")
    p_val.add_argument("timeline")
    p_val.add_argument("--json", action="store_true", help="Machine-readable output.")
    p_val.add_argument("--no-files", action="store_true", help="Skip source file existence checks.")

    p_info = sub.add_parser("info", help="Print a human-readable timeline summary.")
    p_info.add_argument("timeline")

    for name, help_text in (
        ("trim", "Trim a clip (start / duration / in-point)."),
        ("split", "Split a clip at a timeline time."),
        ("move", "Move a clip to a new timeline start."),
        ("duplicate", "Duplicate a clip."),
        ("speed", "Change a clip's playback speed."),
    ):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("timeline")
        sp.add_argument("--clip", required=True, help="Clip id.")
        sp.add_argument("--out", default=None, help="Output path (default: overwrite input).")
        if name == "trim":
            sp.add_argument("--start", type=float, default=None)
            sp.add_argument("--duration", type=float, default=None)
            sp.add_argument("--in", dest="in_point", type=float, default=None)
        elif name == "split":
            sp.add_argument("--at", type=float, required=True, help="Timeline time in seconds.")
        elif name in ("move", "duplicate"):
            sp.add_argument("--start", type=float, default=None)
        elif name == "speed":
            sp.add_argument("--speed", type=float, required=True)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if args.command == "new":
            tl = new_timeline(args.width, args.height, args.fps, args.name)
            out = save_timeline(tl, args.out)
            print(f"[code2vid] timeline -> {out.resolve()}")
            return 0

        tl_path = Path(args.timeline).expanduser()
        tl = load_timeline(tl_path)
        base_dir = tl_path.resolve().parent

        if args.command == "validate":
            issues = validate_timeline(tl, base_dir, check_files=not args.no_files)
            if args.json:
                print(json.dumps({"ok": not has_errors(issues), "issues": issues}, indent=2))
            else:
                for issue in issues:
                    tag = "ERROR" if issue["level"] == "error" else "WARN"
                    clip = f" [{issue['clip']}]" if issue.get("clip") else ""
                    print(f"[code2vid] {tag} {issue['code']}{clip}: {issue['message']}")
                if not issues:
                    print("[code2vid] timeline is valid")
            return 1 if has_errors(issues) else 0

        if args.command == "info":
            print(describe_timeline(tl))
            return 0

        track, clip = find_clip(tl, args.clip)
        if args.command == "trim":
            new_clip = trim_clip(clip, args.start, args.duration, args.in_point)
            track["clips"][track["clips"].index(clip)] = new_clip
        elif args.command == "split":
            left, right = split_clip(clip, args.at)
            idx = track["clips"].index(clip)
            track["clips"][idx:idx + 1] = [left, right]
        elif args.command == "move":
            if args.start is None:
                raise TimelineError("--start is required for move")
            track["clips"][track["clips"].index(clip)] = move_clip(clip, args.start)
        elif args.command == "duplicate":
            dup = duplicate_clip(clip, args.start)
            dup["id"] = _next_clip_id(tl)
            track["clips"].append(dup)
        elif args.command == "speed":
            track["clips"][track["clips"].index(clip)] = set_speed(clip, args.speed)

        issues = validate_timeline(tl, base_dir, check_files=False)
        if has_errors(issues):
            for issue in issues:
                if issue["level"] == "error":
                    print(f"[code2vid] ERROR {issue['code']}: {issue['message']}", file=sys.stderr)
            return 1
        out = save_timeline(tl, args.out or tl_path)
        print(f"[code2vid] timeline updated -> {out.resolve()}")
        return 0
    except TimelineError as exc:
        print(f"[code2vid] ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())






