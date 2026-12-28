# Genre 03 — YouTube Long-Form

**Audience & expectations.** Viewers who chose to watch; they expect a clear
promise, chapters, and momentum. Retention is won by structure, not effects.

**Visual style.** Clean, readable, consistent: one type system, one palette,
talking-head + B-roll + graphics. Motion graphics support the point, never
decorate it.

**Structure (5-15 min).** 0-15 s hook (promise + proof) → 15-45 s roadmap →
chapters of 60-180 s (point → example → visual) → recap → CTA (like/subscribe
or next video).

**Shots & camera.** A-roll (talking head) + B-roll cutaways every 5-15 s;
screen recordings with zoom-ins; graphics for numbers and lists.

**Rhythm & transitions.** Cut on speech pauses; jump cuts to remove filler;
straight cuts only; chapter cards as simple full-screen titles.

**Typography.** One sans family, 2-3 sizes; lower thirds for names; captions
optional; high contrast on busy footage (outline or box).

**Palette.** Neutral background, one accent for emphasis; consistent across
chapters.

**Audio.** Voice first (−16 LUFS), music ducked 10-12 dB under speech, SFX for
transitions; normalize the whole piece to one target.

**Effects.** Simple zooms on screen recordings, highlight boxes, animated
charts; no flashy transitions.

**Amateur mistakes.** Long intro before the promise; music louder than voice;
inconsistent graphics; jump cuts with no B-roll cover; unreadable text on busy
backgrounds.

**Improve.** Cut the first 10 s to the promise; add a B-roll cutaway every
10-15 s; unify the type system; check loudness with `audio_tools.py loudness`.

**Implementation (footage edit).**

```powershell
python scripts\media_analyze.py --input aroll.mp4 --out aroll.json --contact-sheet aroll-sheet.jpg
python scripts\timeline.py new --out episode.json --width 1920 --height 1080 --fps 30
python scripts\render_timeline.py --timeline episode.json --out episode.mp4 `
  --profile youtube-1080p --contact-sheet sheet.jpg --metadata report.json
```

Timeline: `v1` A-roll cuts, `v2` B-roll cutaways, `t1` lower thirds, `a1` music
(ducked), `a2` voice. Subtitles: `"subtitles": {"file": "captions.srt"}`.
