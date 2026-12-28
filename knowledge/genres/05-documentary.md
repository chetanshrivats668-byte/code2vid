# Genre 05 — Documentary

**Audience & expectations.** Viewers who want truth and immersion; they expect
real footage, patient pacing, clear geography, and sound that feels recorded.

**Visual style.** Natural light, real locations, long lenses for intimacy, wide
shots for context; minimal graphics (lower thirds, maps, dates); honest colour.

**Structure (2-10 min).** Cold open (a moment, not a summary) → context →
character + place → tension/turn → resolution → title/credits.

**Shots & camera.** Establishing wides, medium interviews (eyeline slightly off
camera), cutaways of hands/objects, reaction shots; handheld only when motivated.

**Rhythm & transitions.** 3-8 s per shot; straight cuts; dissolves for time
passage; J/L cuts for interviews over B-roll.

**Typography.** Restrained: lower thirds (name + role), dates/places in a corner,
one sans family; no decorative motion.

**Palette.** Natural, slightly desaturated; consistent grade across locations;
match shots with `color_tools.py match`.

**Audio.** Location sound + room tone; interview on its own track; music sparse
and ducked; −16 LUFS; never cover speech with music.

**Effects.** None beyond correction; deflicker/deshake only if the source needs it.

**Amateur mistakes.** Music louder than speech; over-stylised grade; graphics
that compete with the story; jump cuts in interviews without B-roll cover;
ignoring room tone (dead air between cuts).

**Improve.** Add B-roll over interview cuts; match colour across locations; lower
music under speech; add room tone under every cut; check the cold open.

**Implementation (footage edit).**

```powershell
python scripts\media_analyze.py --input interview.mp4 --out interview.json --contact-sheet sheet.jpg
python scripts\color_tools.py match --input a.mp4 --input b.mp4 --out match.json
python scripts\render_timeline.py --timeline doc.json --out doc.mp4 --profile youtube-1080p
```

Timeline: `v1` A-roll, `v2` B-roll, `t1` lower thirds, `a1` music (ducked),
`a2` interview, `a3` room tone. J-cut: interview audio starts 0.5 s before its
picture; L-cut: room tone continues 0.5 s past the cut.
