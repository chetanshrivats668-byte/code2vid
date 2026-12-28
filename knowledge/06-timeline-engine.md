# 06 — Timeline Engine

**Objective.** Edit real footage, images, text and audio with a reproducible JSON
project: `scripts/timeline.py` (schema, validation, operations) and
`scripts/render_timeline.py` (ffmpeg renderer, export profiles, verification).

## Theory

A timeline is a data structure: tracks hold clips; clips reference sources with
in-points, durations, speeds, transforms, effects and audio settings. Keeping the
edit as JSON makes it diffable, scriptable and re-renderable — the same property
that makes code2vid scenes reproducible.

## Selection criteria

| Need | Engine |
|---|---|
| Cut/trim/arrange existing video or audio | timeline renderer |
| Multi-track overlays, transitions, ducking, subtitles | timeline renderer |
| Keyframed motion graphics, complex animation | scene renderer (`render_html.py`), then use the MP4 as a clip |
| 3D product/logo scenes | scene renderer + `assets/three/` templates |

## Inputs

Source media (video/audio/images), the project canvas (width, height, fps), and
the beat plan. Run `media_analyze.py` on sources first.

## Math

- Clip end: `start + duration`. Source out-point: `in + duration × speed`.
- Frame ↔ time: `frame = round(t × fps)`, `t = frame / fps`.
- Transition model: `transition_in {type, duration}` on clip B runs from
  `B.start` to `B.start + duration`; clip A must supply `duration` seconds of
  source handle beyond its out-point (the renderer extends A with `tpad` and
  clamps when the handle is short). Clips never overlap in the JSON.
- Speed: video `setpts=PTS/speed`; audio `atempo` (chained for <0.5 or >2.0).

## Workflow

1. `timeline.py new --out project.json --width 1920 --height 1080 --fps 30`
2. Add tracks/clips (hand-edit JSON or script it). Validate: `timeline.py validate project.json`.
3. Inspect: `timeline.py info project.json`.
4. Edit with CLI ops: `trim`, `split`, `move`, `duplicate`, `speed`.
5. Render: `render_timeline.py --timeline project.json --out final.mp4 --profile youtube-1080p`.
6. Inspect: `inspect_video.py --input final.mp4 --contact-sheet sheet.jpg --closeups crops`.
7. Fix and re-render; keep `--metadata report.json` for the record.

## Code

Minimal two-clip edit with a crossfade, title and music:

```json
{
  "version": 1, "name": "demo", "width": 1920, "height": 1080, "fps": 30,
  "background": "#101418",
  "tracks": [
    {"id": "v1", "type": "video", "clips": [
      {"id": "c1", "source": "a.mp4", "start": 0, "duration": 3, "in": 0.5},
      {"id": "c2", "source": "b.mp4", "start": 3, "duration": 3, "in": 0,
       "transition_in": {"type": "crossfade", "duration": 0.5}}
    ]},
    {"id": "t1", "type": "text", "clips": [
      {"id": "title", "start": 0.5, "duration": 2.5,
       "text": {"content": "SMOKE TEST", "size": 64, "color": "#ffffff", "stroke": 2},
       "transform": {"anchor": "center", "y": -80}}
    ]},
    {"id": "a1", "type": "audio", "clips": [
      {"id": "m1", "source": "music.wav", "start": 0, "duration": 6,
       "audio": {"gain_db": -6, "fade_in": 0.3, "fade_out": 0.8}}
    ]}
  ],
  "audio": {"master_gain_db": 0},
  "subtitles": {"file": "subs.srt", "style": {"size": 44, "outline": 2}}
}
```

```powershell
python scripts\timeline.py validate project.json
python scripts\timeline.py split project.json --clip c1 --at 1.5 --out project.json
python scripts\timeline.py speed project.json --clip c2 --speed 1.5 --out project.json
python scripts\render_timeline.py --timeline project.json --out final.mp4 `
  --profile youtube-1080p --contact-sheet sheet.jpg --metadata report.json
```

## Parameters

- `fit`: `cover` (fill+crop, default), `contain` (letterbox), `stretch`.
- `effects`: `eq`, `curves`, `hue`, `colorbalance`, `lut3d`, `unsharp`, `gblur`,
  `vignette`, `noise`, `fade`, `chromakey`, `colorkey`, `hqdn3d`, `deshake`,
  `deflicker`, `grayscale`, `hflip`, `vflip`, `crop`, `pad`, `rotate`.
- `audio`: `gain_db`, `fade_in` (default 0.05), `fade_out` (default 0.05), `mute`.
- `audio.ducking`: `{target_tracks, sidechain_tracks, threshold, ratio, attack, release}`.
- Text: `content, font, size, color, stroke, stroke_color, align, max_width,
  line_height, padding, background, shadow{offset_x, offset_y, blur, color}`.
- Overlay `transform`: `x, y, anchor` (top-left/center/top-center/bottom-center/…), `scale`.
- Profiles: `presets/export-profiles.json` (youtube-1080p/4k, vertical-1080p,
  square-1080, portrait-4x5, cinema-21x9, web-720p, archival, interchange,
  transparent-webm, gif). CLI flags override profile values.

## Best practices

- Validate before rendering; fix `E_*` errors, read `W_*` warnings.
- Keep sources relative to the timeline file so the project folder is portable.
- Use `--metadata` on every render; it records settings, timings and verification.
- Put complex keyframed motion in HTML scenes; the timeline renderer warns that
  clip `keyframes` are not applied.
- Render a `fast` draft first (`--mode fast`), then the final profile.

## Amateur mistakes

- Overlapping clips on one track (validation error) instead of `transition_in`.
- Forgetting source handles for transitions (renderer clamps and warns).
- Mixing aspect ratios without `fit` (stretched faces).
- Loud music with no ducking under voice (`audio.ducking`).
- Editing the rendered MP4 instead of the timeline JSON.

## Failure detection

- `timeline.py validate` reports `E_OVERLAP`, `E_MISSING_SOURCE`, `E_TRANSITION_DUR`.
- `render_timeline.py` exits 1 with `VERIFY ISSUE` (size/duration mismatch).
- `W_TRANSITION_HANDLE` warning: previous clip too short for the transition.
- `W_AUDIO_TAIL`: audio runs past the last video clip.

## Corrections

| Problem | Fix |
|---|---|
| Overlap error | move the clip or use `transition_in` |
| Transition clamps | lengthen the previous clip or shorten the transition |
| Audio drift | check `speed` on audio clips; atempo keeps sync |
| Wrong framing | set `fit: "contain"` or adjust the source crop |
| Text clipped | reduce `size`, set `max_width`, shorten copy |

## Checklist

- [ ] Timeline validates with no errors
- [ ] Every clip has a measured in/out point
- [ ] Transitions have handles
- [ ] Audio levels and fades set; ducking where voice exists
- [ ] Render verified by ffprobe (`verification.ok`)
- [ ] Contact sheet and key frames inspected

## Acceptance criteria

`render_timeline.py` exits 0 with `verification.ok = true`, the output matches the
timeline duration within 0.2 s, and the inspected frames show the intended edit.

## Cross-references

`03-media-analysis.md`, `05-editing-theory.md`, `07-cuts-and-transitions.md`,
`21-audio-mixing.md`, `23-subtitles.md`, `scripts/timeline.py`, `scripts/render_timeline.py`.

## Sources

- FFmpeg filters: `xfade`, `concat`, `overlay`, `amix`, `sidechaincompress`,
  `loudnorm`, `subtitles`, `tpad`, `atempo` (ffmpeg.org/ffmpeg-filters.html).
- code2vid `presets/export-profiles.json`.

