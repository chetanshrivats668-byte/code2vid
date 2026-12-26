# Grid Systems & Spacing

## Rules that matter

- **One spacing scale.** 8 px base: 8 / 16 / 24 / 32 / 48 / 64 / 96 / 128. Every gap comes from it.
- **One radius scale.** e.g. 10 / 20 / 32 / 999. Same component type = same radius.
- **One stroke scale.** 1 / 2 / 4 px. Same component type = same stroke.
- **Columns:** 12-column grid for editorial/UI-like layouts, 6 for simple posters, 4 for cards.
- **Gutters** are 1-2x the base unit (16-32 px at 1080 wide).
- **Optical alignment beats mathematical alignment** for round shapes and type.

## Code: a 12-column grid at 1080 wide

```css
:root {
  --w: 1080px; --margin: 84px; --cols: 12; --gutter: 24px;
  --col: calc((var(--w) - 2 * var(--margin) - (var(--cols) - 1) * var(--gutter)) / var(--cols));
  --s1: 8px; --s2: 16px; --s3: 24px; --s4: 32px; --s6: 48px; --s8: 64px; --s12: 96px;
  --r-sm: 10px; --r-md: 20px; --r-lg: 32px; --r-pill: 999px;
}
.grid {
  position: absolute; inset: var(--margin);
  display: grid; grid-template-columns: repeat(var(--cols), 1fr); gap: var(--gutter);
}
.span-7 { grid-column: span 7; }
.span-5 { grid-column: span 5; }
```

## Code: consistent card stack

```css
.stack > * + * { margin-top: var(--s3); }        /* 24px between siblings */
.stack > .group + .group { margin-top: var(--s8); }  /* 64px between groups */
```

## Vertical rhythm

- Baseline unit 8 px; line-heights should land on multiples of it where possible.
- Headline block -> subhead: 24-32 px. Subhead -> body: 16-24 px. Section -> section: 64-96 px.
- Bottom margin >= top margin for optical balance (the eye expects more air below).

## Common mistakes

- Arbitrary values (13 px, 27 px, 41 px) that break the rhythm.
- Different gaps between identical components (card A 24 px, card B 32 px).
- Mixed radii on the same component type (pill button + 6 px button in one row).
- Content touching the grid edge with no gutter.
- Using `justify-content: space-between` on a row of 3 items and calling it a grid.

## Checklist

- [ ] All gaps come from one 8 px scale.
- [ ] Radii and strokes come from one scale each.
- [ ] Identical components have identical spacing/radius/stroke.
- [ ] Grid columns and gutters are consistent across the frame.
- [ ] Vertical rhythm: section gaps > group gaps > item gaps.
