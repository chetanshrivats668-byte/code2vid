# 23 — Subtitles and Captions

**Objective.** Produce readable, well-timed captions: parse/validate SRT and VTT,
burn them in with a styled ASS file, or deliver them as a sidecar — without
fabricating transcripts.

## Theory

Captions are typography with a clock. They must be readable at a glance (≤ 2
lines, ≤ 42 characters per line, ≤ 20 characters per second), stay inside safe
areas, and never cover the subject. Burned-in captions are part of the picture;
sidecar files are editable and accessible.

## Selection criteria

| Need | Format | Tool |
|---|---|---|
| Platform upload (YouTube, etc.) | SRT or VTT sidecar | `subtitles.py to-srt/to-vtt` |
| Social video (autoplay, muted) | burned-in styled captions | `subtitles.py convert` + timeline `subtitles` |
| Web player | VTT | `subtitles.py to-vtt` |
| Accessibility | sidecar + burned-in optional | both |
| Word-level timing | not supported natively | sentence-level cues; split manually |

## Inputs

An SRT/VTT file (user-provided or produced by a local transcription tool the
user installed), the video canvas size, and the style (font, size, colour,
outline, position).

## Math

- Reading speed: `CPS = characters / duration`; target ≤ 20 CPS (adult), ≤ 17 comfortable.
- Duration: 0.7 s minimum, 7 s maximum per cue.
- Line length: ≤ 42 characters; ≤ 2 lines.
- Safe area: bottom margin ≈ 8% of height; 9:16 keep captions above the bottom 25%.
- Font size: ≈ 4.5% of frame height (44-48 px at 1080p).

## Workflow

1. Obtain the transcript from the user or a local tool; never invent dialogue.
2. Validate: `subtitles.py validate subs.srt` — fix errors, review warnings.
3. Shift/rescale if the edit changed timing: `subtitles.py shift/rescale`.
4. Convert to ASS with a style sized for the canvas: `subtitles.py convert`.
5. Burn in via the timeline: `"subtitles": {"file": "subs.srt", "style": {...}}`.
6. Inspect frames at each cue: readable, inside safe area, not covering the subject.

## Code

```powershell
python scripts\subtitles.py validate subs.srt
python scripts\subtitles.py shift subs.srt --offset 0.5 --out subs-shifted.srt
python scripts\subtitles.py convert subs.srt --out subs.ass --width 1080 --height 1920
```

```json
"subtitles": {"file": "subs.srt",
  "style": {"font": "Segoe UI", "size": 46, "color": "#ffffff",
            "outline_color": "#000000", "outline": 2, "alignment": "bottom",
            "margin_v": 180, "box": false}}
```

## Parameters

- Style: white text, black outline 2 px (or a box for busy footage), bold on.
- `margin_v`: 8% of height (landscape) or 25% (9:16 bottom safe area).
- `alignment`: bottom (default), top for 9:16 when the subject is low.
- `box: true` for captions over bright/busy footage (BorderStyle 3).

## Best practices

- One sentence per cue; split long lines at natural pauses.
- Keep captions on screen long enough to read twice (CPS ≤ 20).
- Match the caption style to the piece's typography (same family/weight).
- Deliver a sidecar file even when burning in (accessibility, edits).

## Amateur mistakes

- Fabricating a transcript when no audio/transcription exists.
- 3+ lines or 60-character lines (unreadable).
- Captions covering the subject or leaving the safe area.
- Cues that flash for 0.3 s.
- Different caption styles across scenes.

## Failure detection

- `W_READING_SPEED`, `W_LINE_LENGTH`, `W_TOO_MANY_LINES`, `W_TOO_SHORT`, `W_TOO_LONG`.
- `E_TIME_ORDER`, `E_EMPTY_TEXT`, `W_OVERLAP` from `subtitles.py validate`.
- Contact sheet shows captions clipped or over the subject.

## Corrections

| Problem | Fix |
|---|---|
| Too fast | split the cue or extend its duration; shorten the text |
| Too long | break into two cues at a sentence boundary |
| Over the subject | move `alignment` to top or raise `margin_v` |
| Unreadable on bright footage | add outline 2-3 px or `box: true` |
| Out of sync | `subtitles.py shift --offset ±s` |

## Checklist

- [ ] Transcript is real (user-provided or tool-generated)
- [ ] `subtitles.py validate` passes with no errors
- [ ] CPS ≤ 20, ≤ 2 lines, ≤ 42 chars/line
- [ ] Style matches the piece; inside safe areas
- [ ] Frames at each cue inspected

## Acceptance criteria

Every caption is readable in one glance, correctly timed, inside the safe area,
and matches the spoken content verbatim.

## Cross-references

`06-timeline-engine.md`, `16-compositing.md`, `scripts/subtitles.py`,
`references/design/typography.md`, `references/design/accessibility.md`.

## Sources

- Netflix timed-text style guide (CPS, line length, duration heuristics).
- WebVTT / SRT formats; ASS (Advanced SubStation Alpha) style fields.
- FFmpeg `subtitles` filter (libass).
