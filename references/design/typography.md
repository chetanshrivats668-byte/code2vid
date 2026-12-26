# Typography & Font Pairing

Type carries 80% of a code-rendered piece. Get the scale, tracking and line breaks right and the
rest can be simple.

## Rules that matter

- **Two families max.** One display (headlines) + one text (everything else). A single family with
  weight contrast (800 vs 400) is also strong.
- **Modular scale.** 2-4 sizes with a ratio of 1.25-1.5. Example at 1080 wide: 28 / 44 / 96 / 150.
- **Line height.** Display 0.95-1.12, subhead 1.2-1.35, body 1.35-1.55.
- **Tracking.** Display -0.02 to -0.045em; body 0; small uppercase labels +0.08 to +0.16em;
  short kickers up to +0.3em.
- **Measure.** Body 35-75 characters per line; headlines 2-5 words per line.
- **Break lines deliberately.** `<br>` or per-line spans. No orphan word on the last line.
- **Installed fonts only.** Check with `document.fonts.check("700 100px 'Segoe UI'")`.

## Reliable pairings (Windows-safe)

| Display | Text | Feel |
|---|---|---|
| Segoe UI 800 | Segoe UI 400 | clean, modern, neutral |
| Georgia (regular/italic) | Segoe UI | editorial, trustworthy |
| Cambria | Segoe UI | report, academic |
| Impact / Arial Black | Segoe UI | loud, social, thumbnail |
| Bahnschrift (condensed) | Segoe UI | technical, futuristic |
| Consolas | Segoe UI | code, data, dev |
| Palatino Linotype | Segoe UI | luxury, literary |
| Franklin Gothic Medium | Segoe UI | corporate, signage |

Cross-platform fallbacks: `"Segoe UI", "Helvetica Neue", Arial, sans-serif`,
`Georgia, "Times New Roman", serif`, `"Consolas", "Courier New", monospace`.

## Code

```css
:root {
  --fs-hero: 150px; --fs-sub: 44px; --fs-body: 28px; --fs-label: 20px;
  --lh-hero: 0.98; --lh-body: 1.45;
  --tr-hero: -0.04em; --tr-label: 0.16em;
}
.hero {
  font-family: "Segoe UI", Arial, sans-serif;
  font-weight: 800; font-size: var(--fs-hero); line-height: var(--lh-hero);
  letter-spacing: var(--tr-hero);
  text-wrap: balance;            /* avoids orphans in modern Chrome */
}
.label {
  font-size: var(--fs-label); font-weight: 600; text-transform: uppercase;
  letter-spacing: var(--tr-label); color: var(--muted);
}
.num { font-variant-numeric: tabular-nums; }   /* figures that do not jitter */
```

Editorial accent word:

```html
<h1>Slow roast.<br><em style="font-family:Georgia,serif;font-style:italic;font-weight:400">Loud</em> character.</h1>
```

## Common mistakes

- Three or more families, or a display face used for body copy.
- Default tracking on huge type (looks loose and amateur).
- Centred body paragraphs longer than 3 lines.
- Text touching the canvas edge (keep 5-8% margin).
- Placeholder copy ("Lorem ipsum", "[Your headline]") in a deliverable.
- Straight quotes and hyphens instead of curly quotes and en/em dashes.
- Shrinking type to 10-12 px to make copy fit instead of cutting words.

## Checklist

- [ ] At most 2 families; display and text roles are clear.
- [ ] 2-4 sizes from one scale; hierarchy readable at 250 px wide.
- [ ] Display tracking tightened; labels letterspaced.
- [ ] No widows/orphans; line breaks are deliberate.
- [ ] Every string verbatim from the brief, correctly typeset.
- [ ] Fonts actually rendered (no tofu, no silent fallback).
