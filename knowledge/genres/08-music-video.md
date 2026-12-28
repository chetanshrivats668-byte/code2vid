# Genre 08 — Music Video

**Audience & expectations.** Listeners watching the song; they expect the music
to drive everything: cuts, camera, colour, and a visual motif that repeats.

**Visual style.** One strong concept/motif, bold colour, performance + narrative
intercut, rhythmic motion; stylised lighting (coloured gels, strobes on beats).

**Structure (song length).** Intro (establish motif) → verse (performance +
narrative) → chorus (biggest visuals, fastest cuts) → bridge (contrast: slow,
dark) → final chorus → outro/logo.

**Shots & camera.** Performance (artist to camera), narrative (story beats),
abstract (texture/colour); camera moves on the beat; orbit and crane on choruses.

**Rhythm & transitions.** Cut on beats and phrases; straight cuts + match cuts;
speed ramps into choruses; flash frames on accents; ≤ 3 flashes/second.

**Typography.** Lyrics as kinetic type (optional), title/artist at start or end;
one family, consistent placement.

**Palette.** 2-3 colours tied to the song's mood; consistent grade; colour
changes mark sections.

**Audio.** The song is the master; no extra music; SFX only if they serve the
rhythm; master to −14 LUFS (streaming) without clipping.

**Effects.** Light leaks, glow, grain, speed ramps, strobe on beats (careful:
photosensitivity), colour wipes.

**Amateur mistakes.** Cutting on every beat (mechanical); no motif; ignoring
song sections; effects louder than the music; unlicensed audio.

**Improve.** Map the song's sections to visual sections; pick one motif and
repeat it; let the bridge breathe; sync the biggest visual change to the chorus.

**Implementation.**

```powershell
python scripts\music_sync.py --audio song.wav --out sync.json
python scripts\render_html.py --html mv.html --out mv.mp4 --width 1920 --height 1080 `
  --fps 30 --duration 30 --audio song.wav --contact-sheet sheet.jpg
```

```js
const BEATS = { verse: 8.0, chorus: 16.0, bridge: 24.0, final: 32.0 };
const b = C2V.core.beats(BEATS);
window.__seek = (ms) => { const t = ms / 1000; /* section visuals by b */ };
```

Timeline variant: clips on `v1` with `start` on section boundaries; `a1` song
with `loudnorm -14`; `transition_in` only at section changes.
