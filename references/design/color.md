# Color Theory & Palette Selection

## Rules that matter

- **60-30-10.** ~60% dominant field, ~30% secondary (surface + text family), ~10% accent.
- **3-5 core colours** plus neutrals. One accent used sparingly beats five used evenly.
- **No pure black or white.** Use `#0B0E14` / `#101418` and `#F4F1EA` / `#F2F4F8`.
- **Measured contrast.** Body >= 4.5:1, large text (>= 24 px or >= 19 px bold) >= 3:1 against the
  *actual* backdrop. `qa_check.py` measures this for you.
- **One light logic.** Highlights on the light side, shadows opposite.
- **Gradients:** 2-4 stops, slight hue shift, low-to-moderate saturation. Long low-contrast
  gradients band in 8-bit — add 2-4% grain.
- **Semantic colour** stays consistent across every frame (green = good, amber = caution, red = risk).

## Building a palette from a subject

1. Pick the subject's dominant material colour (coffee -> roast brown `#3B2416`).
2. Pick its highlight (crema `#E8C89A`).
3. Pick a complementary accent (lime `#D6FF3F` or vermillion `#E2542C`).
4. Derive a near-black tinted toward the hue (`#0B0E14` -> `#120D0A` for warm subjects).
5. Derive a muted text colour at ~60% luminance of the ink.

```css
:root {
  --bg: #0b0e14; --surface: #141a24; --ink: #f4f1ea; --muted: #aab3c2; --accent: #d6ff3f;
}
```

## Contrast helpers

```js
// WCAG relative luminance + ratio (same maths as qa_check.py)
const lum = (rgb) => {
  const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2]);
};
const contrast = (a, b) => {
  const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};
```

## Tints and shades without a library

```css
.accent-20 { color: color-mix(in oklab, var(--accent) 20%, var(--bg)); }
.accent-60 { color: color-mix(in oklab, var(--accent) 60%, var(--bg)); }
```

## Common mistakes

- Rainbow gradients across the whole canvas (reads as a default template).
- Saturated accent on 40% of the area — nothing stands out any more.
- Grey text on a mid-tone gradient (contrast collapses in the middle).
- Pure `#000` background with pure `#fff` text (halation, harsh edges).
- Different accent colours per scene in one video (breaks continuity).
- Colour as the only carrier of meaning (fails accessibility).

## Checklist

- [ ] 3-5 core colours; accent <= ~10% of the area.
- [ ] Near-black / off-white instead of pure extremes.
- [ ] Body >= 4.5:1, large text >= 3:1 (measured, not eyeballed).
- [ ] One light direction; shadows tinted toward the background hue.
- [ ] Gradient stops smooth, grain added, no banding.
- [ ] Semantic colours consistent across frames.
