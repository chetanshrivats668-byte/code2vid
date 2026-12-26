# Storyboarding & Storytelling

## Rules that matter

- **One idea per piece.** Write it as a single sentence before any code.
- **Structure:** hook (first 2 s) -> development -> payoff -> hold.
- **One new idea every 2-4 s.** Cut or transform; never leave a static slide for long.
- **Show, don't tell:** a number, a shape, a place, a product — not an adjective.
- **Continuity:** keep palette, type and one recurring element across beats.
- **The end frame is the memory.** End on the message + CTA, held.

## The 6-frame storyboard (write this before coding)

```
Frame 1 (0.0-1.0s)  ESTABLISH   dark field, glow, hint of the hero      camera: push begins
Frame 2 (1.0-2.2s)  HERO        object settles into place               camera: push continues
Frame 3 (2.2-3.4s)  CLAIM       headline mask-reveals                   camera: nearly still
Frame 4 (3.4-4.6s)  PROOF       one number / spec / detail callout      camera: small pan
Frame 5 (4.6-5.6s)  OFFER       CTA pops and holds                      camera: stops
Frame 6 (5.6-6.0s)  HOLD        final composition, nothing moves        camera: still
```

## Code: storyboard as data

```js
const STORY = [
  { t: 0.0, shot: 'establish', note: 'glow + hint of hero' },
  { t: 1.0, shot: 'hero',      note: 'orb settles, scale 0.94 -> 1' },
  { t: 2.2, shot: 'claim',     note: 'headline mask reveal, 2 lines' },
  { t: 3.4, shot: 'proof',     note: 'stat 12,480 + label' },
  { t: 4.6, shot: 'offer',     note: 'CTA pops, holds to end' },
];
```

## Story patterns that work

| Pattern | Beats | Best for |
|---|---|---|
| Problem -> Solution -> Proof -> CTA | 4 | product ads, B2B |
| Question -> Reveal -> Detail -> CTA | 4 | launches, teasers |
| Step 1 -> Step 2 -> Step 3 -> Result | 4-5 | explainers, tutorials |
| Before -> After | 2 | transformations, comparisons |
| Hook -> Context -> Insight -> Takeaway | 4 | educational, data stories |

## Writing copy for a storyboard

- Headline: 2-5 words, concrete, no filler.
- Subhead: one sentence, adds a fact the headline cannot carry.
- CTA: a verb + object ("Shop the roast", "Read the report").
- Footnote: date, source, or small print — never invented statistics.

## Common mistakes

- Starting with a logo instead of a hook.
- Five beats that all say the same thing.
- A storyboard that needs 20 s but is rendered at 6 s (or vice versa).
- No payoff — the piece just stops.
- Copy that describes the visual ("A green orb appears") instead of the message.

## Checklist

- [ ] One-sentence concept written down.
- [ ] 4-6 beats with times and a visible change in each.
- [ ] Hook in the first 2 s; payoff before the hold.
- [ ] Copy is concrete and verbatim from the brief.
- [ ] Continuity: palette, type, one recurring element.
- [ ] End frame holds the message + CTA.
