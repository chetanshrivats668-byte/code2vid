# Sound Design & Audio Synchronization

## Syncing motion to user-provided music

Run `python scripts/music_sync.py --audio track.wav --out music-sync.json` to get editable onset
candidates and a rough BPM estimate. Treat the detected times as suggestions: listen to the track,
adjust markers to the musical accents, then use those times in the scene beat table. Pass the same
track to `render_html.py --audio track.wav` for muxing. Avoid moving every element on every beat;
reserve the strongest accents for focal changes, cuts, or title hits.

## Rules that matter

- **Only add audio when it helps or is requested.** A bad synth bed is worse than silence.
- **Self-synthesized or user-provided only.** No copyrighted downloads.
- **Levels:** about -14 to -16 LUFS integrated, true peak <= -1 dBTP. AAC 192 kbps, 48 kHz.
- **Fades:** in 0.1-0.3 s, out 0.4-0.8 s. Never cut abruptly (audible click).
- **Sync accents to visual beats:** hero landing, logo snap, transition whoosh.
- **Keep it sparse:** one bed + 1-3 accents. Speech-like density competes with the visuals.

## Synthesize with ffmpeg

```powershell
# ambient bed (6 s)
ffmpeg -y -f lavfi -i "sine=frequency=220:duration=6" `
  -af "tremolo=f=0.4:d=0.35,lowpass=f=900,volume=0.22,afade=t=in:d=0.4,afade=t=out:st=5.2:d=0.8" `
  -ar 48000 -ac 2 bed.wav

# impact thump (0.35 s)
ffmpeg -y -f lavfi -i "sine=frequency=70:duration=0.35" `
  -af "afade=t=out:st=0.02:d=0.33,volume=0.9" -ar 48000 -ac 2 thump.wav

# whoosh (noise sweep)
ffmpeg -y -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.5" `
  -af "highpass=f=400,lowpass=f=4000,afade=t=in:d=0.15,afade=t=out:st=0.35:d=0.25,volume=0.35" `
  -ar 48000 -ac 2 whoosh.wav
```

## Mix and normalize

```powershell
ffmpeg -y -i bed.wav -i thump.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0[a]" `
  -map "[a]" -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 final.wav
```

## Mux with the renderer

```powershell
python scripts\render_html.py --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --fps 30 --duration 6 `
  --audio bed.wav --audio thump.wav --audio-delay 0.8 --audio-fade-out 0.6 --loudnorm
```

- Repeat `--audio` to mix several tracks (`amix`).
- `--audio-delay` shifts the whole mix; `--audio-gain` in dB; `--loudnorm` normalizes.
- Audio shorter than the video is padded with silence and cut at the video end.
- No `--audio` = silent video (`-an`), which is the correct default.

## Sync table

| Visual event | Sound | Offset |
|---|---|---|
| hero lands | soft thump | 0 ms |
| transition | whoosh | -80 ms (starts just before) |
| logo snap | short click / chime | 0 ms |
| CTA appears | subtle rise | 0 ms |
| end hold | fade out | last 0.6 s |

## Common mistakes

- Loud, busy synth beds that fight the visuals.
- Audio longer than the video with no fade (hard cut).
- Clipping (peak above 0 dBFS).
- Accents that land 200 ms after the visual beat.
- Adding music to a 6 s product clip "because videos have music".

## Checklist

- [ ] Audio is requested or clearly useful.
- [ ] Self-synthesized or user-provided; no downloads.
- [ ] Fade in/out present; no click at the start or end.
- [ ] Loudness about -15 LUFS, peak <= -1 dBTP.
- [ ] Accents aligned to visual beats.
- [ ] Silent video stated explicitly in the reply when no audio.
