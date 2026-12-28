# Genre 06 — Gaming Montage

**Audience & expectations.** Gamers who expect energy: fast cuts, beat sync,
impact frames, and a clear escalation to a climax. Use only authorized footage
(your own captures or licensed clips).

**Visual style.** High contrast, saturated accents, speed ramps, zoom punches,
screen shake on impacts, flash frames on beats.

**Structure (15-45 s).** Cold open with the best moment (2-3 s) → build
(medium clips, rising energy) → drop (fastest cuts, biggest plays) → outro/logo.

**Shots & camera.** 0.3-1.2 s per clip; punch-in zooms on kills/plays; speed
ramps into impacts; match cuts on motion.

**Rhythm & transitions.** Cut on every strong beat in the drop; straight cuts
and whip pans; flash frames (1-2 frames) on accents; ≤ 3 flashes/second.

**Typography.** Bold condensed sans, short callouts ("CLUTCH", "1v3"), impact
titles on the drop; keep text off the action.

**Palette.** Dark UI background, one or two saturated accents; team colours if
relevant.

**Audio.** High-energy track (licensed/synthesized), SFX layered on impacts,
game audio ducked under music; −14 LUFS; no clipping on hits.

**Effects.** Speed ramps, zoom punch, shake, chromatic aberration on hits,
flash frames; keep motion blur on fast moves.

**Amateur mistakes.** Every clip the same length; no escalation; effects on
every frame (no contrast); music clipping; unlicensed footage/music.

**Improve.** Save the best play for the drop; vary clip lengths 0.4/0.8/1.2 s;
add one clean impact frame per big play; check loudness and peaks.

**Implementation.**

```powershell
python scripts\music_sync.py --audio track.wav --out sync.json
python scripts\render_timeline.py --timeline montage.json --out montage.mp4 `
  --profile youtube-1080p --contact-sheet sheet.jpg
```

Timeline: clips on `v1` with `start` on onsets; `speed: 1.5-2.0` on ramp clips;
`transition_in: {"type": "slideleft", "duration": 0.2}` on whip cuts; SFX clips
on `a2` at impact times; music on `a1` with `loudnorm -14`.
