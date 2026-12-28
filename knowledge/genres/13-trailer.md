# Genre 13 — Trailer

**Audience & expectations.** Viewers deciding whether to watch; they expect a
promise, escalation, a montage, and a title card that lands.

**Visual style.** Cinematic contrast, letterbox optional, slow reveals, fast
montage at the climax, title cards between acts.

**Structure (60-120 s).** Setup (world, 0-15 s) → inciting moment (15-30 s) →
escalation montage (30-60 s) → climax montage (60-80 s) → title card (80-90 s)
→ release date/CTA.

**Shots & camera.** Wide establishing, character close-ups, action beats;
slow push-ins in the setup, fast cuts in the montage; match cuts on motion.

**Rhythm & transitions.** Long holds early, accelerating cuts (2 s → 0.5 s);
straight cuts; fade to black between acts; title cards 1.5-2.5 s.

**Typography.** Title card: large display type, wide tracking, centered; release
date small caps; one family.

**Palette.** Desaturated setup, saturated climax; one accent for the title.

**Audio.** Low drone → riser → impact on the title; music ducked under dialogue
lines; −14 LUFS; peak ≤ −1 dBTP.

**Effects.** Speed ramps, flash frames, light leaks, grain; no effect on the
title card itself.

**Amateur mistakes.** Revealing everything; flat pacing; title card too short;
music louder than dialogue; no clear release info.

**Improve.** Withhold the full answer; accelerate the montage; hold the title
≥ 2 s; add one silence before the impact.

**Implementation.**

```powershell
python scripts\render_timeline.py --timeline trailer.json --out trailer.mp4 `
  --profile cinema-21x9 --contact-sheet sheet.jpg --metadata report.json
```

Timeline: `v1` clips with accelerating durations; `t1` title cards (text clips,
`fade_in`/`fade_out` 0.3 s); `a1` music with `loudnorm -14`; `a2` dialogue lines
(ducking on `a1`). Scene variant: `render_html.py` with `BEATS` per act.
