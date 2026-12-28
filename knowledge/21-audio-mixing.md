# 21 — Audio Mixing

**Objective.** Deliver clean, balanced sound: dialogue intelligible, music
supporting, effects motivated, loudness on target, no clipping, no dead air.

## Theory

The mix is a hierarchy: dialogue/voice first, music second, effects third,
ambience last. Loudness is measured in LUFS (integrated), peaks in dBTP. Every
platform normalises loud uploads down, so a hotter mix is not louder — it is
just more distorted. Ducking (sidechain compression) keeps music under voice.

## Selection criteria

| Element | Target level | Tool |
|---|---|---|
| Dialogue / voice | −16 to −14 LUFS integrated; peaks ≤ −1 dBTP | `loudnorm`, `acompressor` |
| Music bed | 6-12 dB under voice; ducked | `volume`, `sidechaincompress` |
| SFX / accents | peaks −6 to −3 dB below voice | `volume`, `afade` |
| Ambience | −30 to −24 LUFS | `volume` |
| Master | platform target (see table) | `loudnorm=I=…:TP=-1` |

Platform targets (common delivery values; verify current guidance before publishing):

| Target | LUFS | Note |
|---|---|---|
| YouTube / Spotify | −14 | platforms normalise toward about −14 |
| Apple Music | −16 | Sound Check |
| Podcast | −16 | common podcast target |
| Broadcast (EBU R128) | −23 | broadcast standard |
| Short-form social | −14 | platforms do not publish exact values |

## Inputs

Audio clips (voice, music, SFX, ambience), the timeline, and the delivery
platform. Run `audio_tools.py analyze` on each source first.

## Math

- Loudness: EBU R128 integrated LUFS; true peak in dBTP.
- Ducking: `sidechaincompress` threshold 0.03-0.08, ratio 6-12, attack 10-30 ms,
  release 200-500 ms.
- Fades: 5-50 ms to avoid clicks; 0.3-1.0 s for musical fades.
- Gain: `volume=<dB>dB`; −6 dB ≈ half amplitude.
- Mix: `amix=inputs=N:normalize=0` (manual gains, no auto-normalisation).

## Workflow

1. Analyze sources: `audio_tools.py analyze --input voice.wav --waveform wave.png`.
2. Set per-clip `gain_db` and fades in the timeline.
3. Put voice on its own track; music on another; enable `audio.ducking` with
   `target_tracks: ["a1"]` (music) and `sidechain_tracks: ["a2"]` (voice).
4. Set the master target: `--loudnorm -14` (or the profile's value).
5. Render, then verify: `audio_tools.py loudness --input final.mp4 --target -14`.
6. Listen for clicks at cuts, dead air, and music masking speech.

## Code

```json
"audio": {
  "master_gain_db": 0,
  "ducking": {"target_tracks": ["a1"], "sidechain_tracks": ["a2"],
              "threshold": 0.05, "ratio": 8, "attack": 20, "release": 400}
}
```

```powershell
python scripts\audio_tools.py analyze --input voice.wav --waveform voice.png
python scripts\audio_tools.py chain --preset voice
python scripts\audio_tools.py loudness --input final.mp4 --target -14
```

## Parameters

- Voice chain: `highpass=f=80`, −2 dB at 250 Hz, +3 dB at 3 kHz, compressor 3:1.
- Music: gentle low shelf +1.5 dB at 60 Hz, −1 dB at 12 kHz, limiter 0.89.
- Fades: clip `fade_in`/`fade_out` 0.05 s default; music 0.3-1.0 s.
- Loudness tolerance: ±1.5 LU around the target.

## Best practices

- Voice always wins: duck music 6-12 dB under speech.
- Fade every clip in/out by at least 5 ms to prevent clicks.
- Keep one loudness target for the whole piece; do not mix per-clip targets.
- Check the waveform for clipping (flat tops) and silence gaps.

## Amateur mistakes

- Music louder than voice; no ducking.
- Hard cuts on audio (clicks) — no fades.
- Mixing to −8 LUFS "to be loud" (platforms turn it down; peaks clip).
- Dead air at the start or between scenes.
- Different loudness per scene.

## Failure detection

- `W_LOUD` (> −10 LUFS), `W_QUIET` (< −30 LUFS), `W_PEAK` (> −0.5 dBTP), `W_CLIP`.
- `I_SILENCE` segments > 1 s.
- Waveform shows flat tops (clipping) or long flat lines (silence).
- Voice unintelligible under music (listen at low volume).

## Corrections

| Problem | Fix |
|---|---|
| Music masks voice | enable ducking; lower music `gain_db` 6-12 dB |
| Clicks at cuts | add 5-50 ms fades |
| Too loud/quiet | `--loudnorm <target>`; re-check with `audio_tools.py loudness` |
| Clipping | lower master gain; limiter; re-render |
| Dead air | trim silence segments; add room tone or music |

## Checklist

- [ ] Sources analyzed (loudness, peaks, silence)
- [ ] Voice/music/SFX hierarchy set
- [ ] Ducking configured where voice exists
- [ ] Fades on every clip
- [ ] Final loudness within ±1.5 LU of target; peak ≤ −1 dBTP

## Acceptance criteria

Dialogue is intelligible at low volume, the mix sits on the platform target, and
there are no clicks, clips or dead-air gaps.

## Cross-references

`22-beat-synchronization.md`, `06-timeline-engine.md`, `scripts/audio_tools.py`,
`scripts/music_sync.py`, `references/design/sound-design.md`.

## Sources

- EBU R128 / ITU-R BS.1770 loudness; FFmpeg `loudnorm`, `ebur128`,
  `sidechaincompress`, `acompressor`, `alimiter` (ffmpeg.org/ffmpeg-filters.html).
- Platform loudness guidance (YouTube/Spotify/Apple) — verify current values.
