# 22 — Beat Synchronization

**Objective.** Use music structure to time cuts, camera moves, text and effects —
deliberately, not by snapping every element to every beat.

## Theory

Music has a pulse (tempo, BPM), accents (onsets, beats, downbeats) and sections
(intro, build, drop, outro). Visual sync works when a few key events land on
strong accents and the rest of the motion flows between them. Syncing everything
to every beat feels mechanical; syncing nothing feels disconnected.

## Selection criteria

| Visual event | Sync to | Precision |
|---|---|---|
| Hard cut / scene change | downbeat or strong onset | ±1 frame |
| Text reveal | beat | ±2 frames |
| Camera push / zoom accent | build or drop | ±2 frames |
| Particle burst / flash | strong onset | ±1 frame |
| Speed ramp | build-up into a drop | ramp 0.3-0.8 s |
| Continuous motion | tempo (BPM) | approximate |

## Inputs

A user-provided or synthesized audio track, `scripts/music_sync.py` output
(`onsets_seconds`, `estimated_bpm`), and the beat plan.

## Math

- Tempo: `BPM = 60 / median(onset intervals)` (0.3-1.0 s intervals).
- Beat grid: `t_n = t_0 + n × 60/BPM`; snap events to the nearest grid point.
- Onset detection: RMS envelope → positive flux → threshold = median + k·MAD.
- Energy: RMS per window; sections = sustained changes in energy.

## Workflow

1. Run `music_sync.py --audio track.wav --out music-sync.json`.
2. Review `onsets_seconds` and `estimated_bpm`; pick 4-8 anchor beats (not all).
3. Place cuts/text/camera accents on the anchors; let other motion flow.
4. Pass the same track to the renderer (`--audio track.wav` or timeline audio clip).
5. Inspect frames at each anchor (±1 frame) and listen at the cut points.
6. Adjust: if a cut feels late, move it 1-2 frames earlier.

## Code

```powershell
python scripts\music_sync.py --audio track.wav --out music-sync.json
```

```js
// scene beats from selected onsets
const BEATS = { cut1: 1.82, title: 3.64, drop: 5.46, cta: 7.28 };
const b = C2V.core.beats(BEATS);
window.__seek = (ms) => {
  const t = ms / 1000;
  title.style.opacity = b.p(t, 'title', 0.4);
  flash.style.opacity = String(Math.max(0, 1 - Math.abs(t - BEATS.drop) * 8));
};
```

Timeline: set clip `start` values to the chosen onset times; use
`transition_in` only on the drop.

## Parameters

- Anchor density: 1 accent per 1-2 s in a promo; 1 per 4-8 s in a documentary.
- Snap tolerance: ±1 frame at 30 fps (33 ms); do not chase ±5 ms.
- Speed ramp: 0.3-0.8 s into the drop; hold the fast section 0.5-1.5 s.
- BPM range: 60-180; halve/double outliers to fit.

## Best practices

- Choose anchors by musical phrase, not by every detected onset.
- Let continuous motion (camera, particles) run on tempo, not on beats.
- Sync the biggest visual change to the biggest musical change.
- Verify by listening: if the cut feels early/late, trust the ear over the numbers.

## Amateur mistakes

- Every element flashing on every beat (strobing, unreadable).
- Cuts on weak onsets while strong beats pass unmarked.
- Ignoring the music's sections (drop lands on a quiet bar).
- Using copyrighted music without permission — use licensed or synthesized audio.

## Failure detection

- Contact sheet shows a cut 2+ frames off the intended beat.
- Visual accents land on off-beats (feel "drunk").
- The drop has no visual change (anticlimax).
- More than 3 flashes per second (photosensitivity risk).

## Corrections

| Problem | Fix |
|---|---|
| Cut feels late | move 1-2 frames earlier; re-check onset |
| Too many syncs | keep only the 4-8 strongest anchors |
| Drop anticlimax | add the biggest visual change at the drop |
| Strobing | reduce flash frequency to ≤ 3/s; soften opacity |

## Checklist

- [ ] Onsets reviewed; anchors chosen deliberately
- [ ] Cuts/text/camera accents on anchors (±1 frame)
- [ ] Continuous motion on tempo
- [ ] Audio and video use the same track
- [ ] ≤ 3 flashes per second

## Acceptance criteria

The edit feels musical: key visual events land on strong accents, and nothing
flashes mechanically on every beat.

## Cross-references

`21-audio-mixing.md`, `05-editing-theory.md`, `07-cuts-and-transitions.md`,
`scripts/music_sync.py`, `references/design/sound-design.md`.

## Sources

- Onset detection: spectral/RMS flux with robust threshold (code2vid `music_sync.py`).
- Tempo estimation from inter-onset intervals; EBU R128 for levels.
