# 02 — Visual Storytelling

**Objective.** Give every video a structure that holds attention: a hook, a
promise, escalation, and a payoff. Structure is what separates a sequence of
pretty shots from a piece that means something.

## Theory

Audiences watch for change. A story is a chain of cause and effect: something is
shown, something is at stake, something changes, and the change is resolved.
In short-form video the whole arc compresses into seconds:

| Structure | Shape | Typical length |
|---|---|---|
| Hook → Promise → Proof → CTA | attention, claim, evidence, action | 6-30 s ads |
| Problem → Agitate → Solve | pain, stakes, relief | 15-60 s explainers |
| Setup → Escalation → Payoff | world, tension, release | 30-120 s brand films |
| Question → Exploration → Answer | curiosity, journey, insight | 60-300 s education |
| Montage (theme + variations) | motif, rhythm, climax | music videos, reels |

## Selection criteria

- **Product ad:** Hook (product in darkness) → Reveal (light, detail) → Proof (feature) → CTA.
- **Explainer:** Question first, then 3-5 steps, one idea per shot, recap at the end.
- **Documentary:** character + place → tension → turn → resolution; let shots breathe.
- **Trailer:** promise → escalation → montage → title card; withhold the full answer.
- **Social short:** hook in the first second, one idea, one CTA, loop-friendly ending.

## Inputs

The creative brief (`01-creative-brief.md`), the copy, and the asset list. For
footage edits, the media analysis report (`03-media-analysis.md`) tells you which
shots can carry which beat.

## Math

- Beat budget: `beats ≈ duration / 1.5` for promos, `duration / 3` for explainers.
- Hook: first 1-2 s must contain the subject or the promise (no logo-only intros).
- Payoff hold: final CTA/logo ≥ 1.2 s; end card ≥ 2 s for 30 s+ pieces.
- Escalation: each beat should add one new element (scale, speed, colour, sound).

## Workflow

1. Write the one-sentence objective from the brief.
2. Pick a structure from the table; write 3-6 beats with times.
3. Assign each beat a purpose: hook / context / proof / emotion / CTA.
4. Delete any beat that does not advance the objective (filler).
5. Map beats to shots or scenes; note the visual change at each beat boundary.
6. Check the ending: does the last frame answer the objective?

## Code

Beat table used by scene code (`assets/components/timeline.js`):

```js
const BEATS = { hook: 0.0, reveal: 0.8, proof: 2.2, cta: 3.6, hold: 4.8 };
const b = C2V.core.beats(BEATS);
window.__seek = (ms) => {
  const t = ms / 1000;
  hero.style.opacity = b.p(t, 'reveal', 0.7);
  cta.style.transform = `scale(${0.9 + 0.1 * b.p(t, 'cta', 0.5)})`;
};
```

Timeline equivalent (footage edit): one clip per beat, cut on the beat boundary,
`transition_in` only where the story changes place or time.

## Parameters

- 6 s promo: 4 beats (0.0 / 0.8 / 2.4 / 4.0), CTA holds 1.5-2 s.
- 15 s explainer: 5-6 beats, 2-3 s each, recap beat at 12 s.
- 30 s brand film: 6-8 beats, one emotional turn around 60-70% of the runtime.
- 60 s+ : add a mid-point re-hook (new question or visual surprise).

## Best practices

- Open on the most interesting image, not the logo.
- One idea per beat; if a beat needs two sentences to explain, split it.
- Make the ending earn the beginning: the last frame should echo the hook.
- Use contrast between beats (dark→light, wide→close, slow→fast) to mark change.

## Amateur mistakes

- Logo intro, then content, then logo outro — no hook, no reason to stay.
- Five features in six seconds; nothing is remembered.
- A montage with no escalation: every shot at the same energy.
- Ending on a fade to black with no CTA or resolution.

## Failure detection

- You cannot name the purpose of a beat.
- The piece could be reordered without changing its meaning (no causal chain).
- The first second contains only a logo or a title.
- The last 1.2 s contains no CTA, logo or resolution.

## Corrections

Cut filler beats; move the strongest image to frame 0; merge two weak beats into
one; add a re-hook at the midpoint; extend the CTA hold; re-render and re-check
the beat boundaries on the contact sheet.

## Checklist

- [ ] Structure chosen and written as timed beats
- [ ] Every beat has a purpose
- [ ] Hook in the first 1-2 s
- [ ] Escalation adds something per beat
- [ ] Payoff/CTA holds ≥ 1.2 s
- [ ] No filler beats

## Acceptance criteria

A viewer can retell the piece in one sentence after one viewing, and the final
frame delivers the brief's objective.

## Cross-references

`01-creative-brief.md`, `05-editing-theory.md`, `references/design/storyboarding.md`,
`knowledge/genres/` (per-genre structures).

## Sources

- code2vid `references/quality-playbook.md` (motion rules, read time).
- Classical three-act and problem-solution structures; montage theory (Eisenstein)
  summarised in `05-editing-theory.md`.
