# 27 — Self-Correction Engine

**Objective.** Improve a draft through a bounded, evidence-based loop: render →
inspect → diagnose → fix the highest-impact defect → re-render → compare → keep
or revert. Never regenerate everything when one scene is wrong.

## Theory

Professional editing is iteration, not inspiration. Each pass targets the
biggest problem visible in the actual output. Fixing in priority order prevents
polishing a shot that will be cut, and comparing versions prevents "fixes" that
make things worse.

## Selection criteria (fix priority)

1. Missing content / wrong information (copy, facts, assets)
2. Narrative clarity (can a viewer follow it?)
3. Composition and readability (text, contrast, safe areas)
4. Timing and continuity (cuts, pacing, sync)
5. Geometry and graphic quality (alignment, spacing, shapes)
6. Motion quality (easing, jitter, flicker)
7. Colour consistency (exposure, white balance, shot match)
8. Audio quality (levels, ducking, clicks)
9. Visual effects (glow, particles, transitions)
10. Encoding and compression (CRF, banding, file size)

## Inputs

The draft render, its QA artifacts (contact sheet, key frames, `qa_check.py` /
`inspect_video.py` reports), the source code or timeline, and the brief.

## Math

- Bounded loop: stop when no P0/P1 remains or after **3 passes** with no
  meaningful gain.
- Read time: `words × 0.25 + 0.4 s`; CTA hold ≥ 1.2 s.
- Contrast: body ≥ 4.5:1, large text ≥ 3:1 (WCAG).
- Loudness: within ±1.5 LU of target; peak ≤ −1 dBTP.

## Workflow

1. Render the draft (`--mode fast` while iterating).
2. Generate inspection artifacts: contact sheet, key frames, QA JSON.
3. **Look at the frames.** List concrete defects with locations and times.
4. Rank by the priority list; pick the single highest-impact defect.
5. Diagnose the cause in the source (not the symptom in the render).
6. Fix it; re-render only the affected scene/section.
7. Compare before/after on the same frames; keep the improvement, revert regressions.
8. Repeat until clean or the pass limit is reached.
9. Render the final deliverable and verify it.

## Code

```powershell
# draft
python scripts\render_html.py --html teaser.html --out draft.mp4 --width 1080 --height 1920 `
  --fps 30 --duration 6 --mode fast --contact-sheet draft-sheet.jpg --key-frames draft-keys
# objective checks
python scripts\qa_check.py --html teaser.html --width 1080 --height 1920 --duration 6 --out draft.mp4 --json
# footage edit inspection
python scripts\inspect_video.py --input draft.mp4 --contact-sheet sheet.jpg --closeups crops
```

```python
# keep/revert: compare two renders on the same frames
import subprocess, json
def probe(p):
    return json.loads(subprocess.run(["ffprobe","-v","error","-print_format","json",
        "-show_format","-show_streams",p], capture_output=True, text=True).stdout)
```

## Parameters

- Pass limit: 3 passes without meaningful gain → stop and report honestly.
- Draft mode: `fast` (scale 1.5, CRF 20-24); final: `balanced`/`professional`.
- Key frames: at every beat + first/last frame.
- Re-render scope: the affected scene only, not the whole piece.

## Best practices

- Fix the cause in code, not the symptom in the render.
- One defect per pass; re-check the whole frame after each fix.
- Keep the previous render until the new one is verified better.
- Report what was inspected and what remains imperfect — never claim perfection.

## Amateur mistakes

- Regenerating the whole video for a one-scene fix.
- Fixing cosmetic issues while copy is wrong.
- "Fixing" without re-inspecting (new defects introduced).
- Claiming quality scores that were never measured.
- Infinite polishing loops with no stop condition.

## Failure detection

- The same defect appears in two consecutive passes (fix did not address the cause).
- A fix improves one frame and breaks another (regression).
- QA passes but the frames still look wrong (technical ≠ artistic).
- Pass count exceeds the limit without measurable gain.

## Corrections

| Situation | Action |
|---|---|
| Defect persists | re-diagnose the cause; change approach, not parameters |
| Regression | revert to the previous version; try a narrower fix |
| QA green, looks wrong | inspect frames; add the missing check to the list |
| Loop not converging | stop at the pass limit; report the remaining defect |

## Checklist

- [ ] Draft rendered and inspected (frames actually viewed)
- [ ] Defects listed with locations and priority
- [ ] Fixes applied to the cause, one per pass
- [ ] Before/after compared; regressions reverted
- [ ] Pass limit respected
- [ ] Final render verified and reported honestly

## Acceptance criteria

Each pass removes a named defect without introducing a new one; the final render
has no P0/P1 issues and the remaining imperfections are documented.

## Cross-references

`26` (`references/qa-checklist.md`), `25-temporal-consistency.md`,
`scripts/qa_check.py`, `scripts/inspect_video.py`, `references/quality-playbook.md`.

## Sources

- code2vid `references/qa-checklist.md` (inspection loop and delivery gate);
  `references/quality-playbook.md` (defect → fix table).
