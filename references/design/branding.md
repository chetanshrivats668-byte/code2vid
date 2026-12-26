# Branding & Graphic Design

## Rules that matter

- **A brand is a system:** mark, wordmark, palette, type, spacing, motion. Reuse the same tokens
  everywhere so every frame looks like the same company.
- **Logo clear space** = 0.5-1x the mark's height on all sides. Never crowd it.
- **Logo minimum size:** readable at 48 px wide. Below that, use the mark only.
- **One accent per brand.** If the brand has two, one is primary and the other is a rare highlight.
- **Consistency beats novelty:** the same radius, stroke and easing across every asset.
- **Do not invent brand facts** (founding year, awards, prices, certifications). Use only what the
  user gave you, or clearly fictional copy for fictional brands.

## Code: brand tokens

```css
:root {
  --brand: #d6ff3f;
  --brand-ink: #0b0e14;
  --brand-radius: 999px;
  --brand-font: "Segoe UI", Arial, sans-serif;
  --brand-ease: cubic-bezier(0.16, 1, 0.3, 1);
}
```

## Code: a simple, honest logo lockup

```html
<div class="lockup">
  <svg class="mark" viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
    <circle cx="24" cy="24" r="20" fill="none" stroke="currentColor" stroke-width="4"/>
    <circle cx="24" cy="24" r="8" fill="currentColor"/>
  </svg>
  <span class="wordmark">Ember &amp; Oak</span>
</div>
```

```css
.lockup { display: flex; align-items: center; gap: 16px; color: var(--brand-ink); }
.wordmark { font-family: var(--brand-font); font-weight: 800; letter-spacing: -0.02em; font-size: 34px; }
```

## Code: brand-consistent CTA

```css
.cta {
  display: inline-flex; align-items: center; gap: 12px;
  padding: 24px 48px; border-radius: var(--brand-radius);
  background: var(--brand); color: var(--brand-ink);
  font-weight: 700; font-size: 40px; letter-spacing: -0.01em;
  box-shadow: 0 2px 6px rgba(0,0,0,.35), 0 24px 60px rgba(0,0,0,.45);
}
```

## Iconography

- Draw icons from one family: same stroke width, same corner radius, same optical size.
- 24 px grid, 2 px stroke, round caps is a safe default.
- Do not mix filled and outline icons in the same row.
- Do not use emoji as artwork.

## Common mistakes

- Recolouring the logo per scene.
- Stretching or rotating the mark.
- A different accent colour in every asset.
- Fake badges ("#1 in the world", "Award winning") with no basis.
- Logo crammed into a corner at 24 px with no clear space.

## Checklist

- [ ] Brand tokens defined once in `:root` and reused.
- [ ] Logo has clear space and is legible at its rendered size.
- [ ] One accent colour; consistent radius/stroke/easing.
- [ ] No invented facts, awards or statistics.
- [ ] Icons come from one family.
