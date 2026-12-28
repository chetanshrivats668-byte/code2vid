# Genre 07 — Anime-Style Edit (Authorized Media Only)

**Audience & expectations.** Fans of anime edits (AMVs, "phonk" edits); they
expect rhythm, impact frames, colour pops and a strong emotional arc. **Use only
media you are authorized to use** (your own art, licensed footage, or
permission); never scrape copyrighted episodes.

**Visual style.** High-contrast colour grading, glow on highlights, speed ramps,
impact frames, zoom punches, chromatic aberration on hits, letterbox optional.

**Structure (15-60 s).** Hook (best frame + beat) → build (character moments) →
drop (fastest cuts on the strongest beat) → emotional hold → end card.

**Shots & camera.** 0.3-1.0 s cuts; punch-ins on faces; speed ramps into hits;
match cuts on eye lines and motion; hold 1-2 s on the emotional beat.

**Rhythm & transitions.** Beat-synced cuts; flash frames; whip pans; one
transition language; ≤ 3 flashes/second.

**Typography.** Minimal: a short lyric line or title, bold sans, centered or
lower third; no clutter over faces.

**Palette.** One dominant hue + complementary accent; crushed blacks, glowing
highlights; consistent grade across clips.

**Audio.** Licensed/synthesized track; SFX on impacts; −14 LUFS; no clipping.

**Effects.** Speed ramps, glow/bloom, chromatic aberration, shake, flash frames,
grain; keep motion blur on fast moves.

**Amateur mistakes.** Unlicensed source material; effects on every frame; no
emotional beat (all speed); mismatched colour between clips; text over faces.

**Improve.** Pick one emotional hold; match colour across clips
(`color_tools.py match`); reduce effects to accents only; sync the drop to the
strongest beat.

**Implementation.**

```powershell
python scripts\color_tools.py match --input clip1.mp4 --input clip2.mp4 --out match.json
python scripts\render_timeline.py --timeline edit.json --out edit.mp4 --profile vertical-1080p
```

Timeline: `v1` clips with `speed` ramps and `transition_in` whips; `effects`:
`eq` (contrast 1.15, saturation 1.1), `noise` 4, `vignette`; `a1` music with
`loudnorm -14`; `a2` SFX on impacts. Document the licence/permission for every
source clip in the project notes.
