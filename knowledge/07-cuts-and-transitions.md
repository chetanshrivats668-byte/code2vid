# 07 — Cuts and Transitions

**Objective.** Choose the right way to move from shot A to shot B — usually a
straight cut — and implement it with the correct timing and curve in either engine.

## Theory

A transition is punctuation. A cut is a comma; a dissolve is "later"; a fade is
"the end"; a whip is "energy". Every animated transition draws attention to the
edit itself, so it must carry meaning. **A professional straight cut is often
better than an unnecessary animated transition.**

## Selection criteria

| Transition | Narrative purpose | Use when | Avoid when | Timing | Curve | Implementation |
|---|---|---|---|---|---|---|
| Straight cut | continuity | same scene, continuous action | place/time/energy changes | frame-accurate | — | adjacent clips, no transition |
| Jump cut | compress time, energy | vlog, tutorial, montage | narrative continuity matters | remove 0.5-2 s | — | trim middle of a clip |
| Match cut | link ideas by shape/motion | thematic connection | shapes do not match | cut on motion | — | align subject position across clips |
| J-cut | sound leads picture | new scene's audio arrives early | audio belongs to current shot | 0.3-1.0 s lead | — | audio clip starts before video clip |
| L-cut | picture changes, sound lingers | reaction over previous audio | new shot needs its own sound | 0.3-1.0 s tail | — | audio clip extends past video |
| Cross dissolve | passage of time, soft change | montage, epilogue, mood shift | fast-paced action | 0.4-1.0 s | inOutCubic | `transition_in: crossfade` / `xfade=fade` |
| Fade to/from black | chapter break, ending | start/end of piece or act | mid-scene | 0.5-1.5 s | inOutSine | `fadeblack` / `fade` effect |
| Whip pan | energy, comedic beat | fast movement motivated by camera | calm content | 0.2-0.4 s | outExpo in, inExpo out | `whip` (JS) / `slideleft`+blur |
| Mask reveal | reveal through a shape | logo, product, graphic system | no shape motif | 0.4-0.8 s | inOutCubic | `wipe`/`iris` (JS) / `wipeleft`/`circleopen` |
| Object-matched | continuity through an object | object fills frame in both shots | no matching object | cut on match | — | align object scale/position |
| Shape morph | playful, branded | brand shapes, UI | serious documentary | 0.5-0.8 s | inOutCubic | `morph` (JS) |
| Zoom transition | push into detail | reveal, emphasis | disorientation | 0.3-0.6 s | inOutCubic | `zoom` (JS) / `zoomin` |
| Motion-matched | invisible cut on movement | action continues | movement stops | cut mid-motion | — | match velocity across clips |
| Speed-ramp | accent, energy spike | music hits, sports | dialogue | 0.3-0.8 s ramp | ease-in-out | `speed` keyframes / `setpts` |
| Light leak | warmth, nostalgia | flashback, brand film | clinical content | 0.4-0.8 s | sin(πp) | `light` (JS) / `fadewhite` |

## Inputs

Two adjacent clips (or layers), the transition type, and the duration. In the
timeline engine the previous clip needs `duration` seconds of source handle.

## Math

- Progress: `p = ease(seg(t, start, start + dur))`; `seg` clamps to 0..1.
- Whip: `blur = sin(π·raw) × 18 px`, translate `(1−p)×100%`.
- Zoom: A scales `1 → 1.25` with opacity `1−p`; B scales `0.85 → 1` with opacity `p`.
- Light leak: overlay opacity `sin(π·raw)` over a crossfade.
- Morph: shape grows `0.05 → 1.65` scale, radius `50% → 0%` over the first 55%,
  B reveals over the last 55% (overlap 10%).
- xfade offset in the timeline renderer = previous clip's timeline end.

## Workflow

1. Ask what the transition means; if the answer is "it looks cool", use a cut.
2. Pick the type from the table; set duration within the stated range.
3. In the timeline: `transition_in: {type, duration}` on the incoming clip.
4. In a scene: `C2V.transition('#a', '#b', {kind}).apply(t, start, dur)`.
5. Inspect frames at 25%, 50%, 75% of the transition (contact sheet or key frames).
6. Check the audio at the same boundary (J/L cut or crossfade).

## Code

Timeline JSON:

```json
{"id": "c2", "source": "b.mp4", "start": 3.0, "duration": 3.0,
 "transition_in": {"type": "crossfade", "duration": 0.5}}
```

Scene renderer:

```js
const tr = C2V.transition('#sceneA', '#sceneB', { kind: 'whip', direction: 'left' });
window.__seek = (ms) => tr.apply(ms / 1000, 2.4, 0.35);
```

## Parameters

- Duration: whip 0.2-0.4 s; dissolve 0.4-1.0 s; fade 0.5-1.5 s; morph/zoom 0.4-0.8 s.
- Never chain two animated transitions back to back.
- Keep the same visual system across a transition (same accent colour, same type).
- Timeline `TRANSITION_TYPES`: crossfade, fade, fadeblack, fadewhite, wipeleft/right/up/down,
  slideleft/right/up/down, circleopen/close, radial, smoothleft/right/up/down,
  pixelize, dissolve, hblur, zoomin.

## Best practices

- Default to a straight cut; earn every animated transition.
- Cut on motion; transitions on stillness look like a slideshow.
- Match the transition's energy to the music (see `22-beat-synchronization.md`).
- Use one transition language per piece (e.g. only wipes, only dissolves).

## Amateur mistakes

- A different transition on every cut (visual noise).
- 1-second dissolves between fast action shots (kills pace).
- Whip pans with no motion blur (reads as a slide).
- Transitions that hide a bad cut instead of fixing the cut.
- Fade to black in the middle of a continuous scene.

## Failure detection

- The contact sheet shows a muddy 50% frame (dissolve over busy footage).
- Transition duration > 1.5× the shorter clip.
- Two transitions overlap (validation error / clamped handle).
- The transition draws attention away from the subject.

## Corrections

| Problem | Fix |
|---|---|
| Muddy dissolve | shorten to 0.4 s or use a cut |
| Whip feels like a slide | add blur, shorten to 0.25 s, add motion in both shots |
| Transition clamps | lengthen the previous clip or shorten the transition |
| Too many effects | replace all but one with straight cuts |

## Checklist

- [ ] Every transition has a narrative reason
- [ ] Duration within the recommended range
- [ ] Handles available (timeline) / layers prepared (scene)
- [ ] Frames at 25/50/75% inspected
- [ ] Audio boundary handled (J/L cut or crossfade)

## Acceptance criteria

A viewer cannot point to a transition that felt wrong, and the cuts that remain
are invisible or intentionally visible.

## Cross-references

`05-editing-theory.md`, `06-timeline-engine.md`, `08-animation-curves.md`,
`assets/components/transitions.js`, `22-beat-synchronization.md`.

## Sources

- FFmpeg `xfade` transition list (ffmpeg.org/ffmpeg-filters.html#xfade).
- code2vid `assets/components/transitions.js`; `references/quality-playbook.md` (transition timing).

