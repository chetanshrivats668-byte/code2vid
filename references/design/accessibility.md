# Accessibility & Readability

## Rules that matter

- **Contrast:** body text >= 4.5:1, large text (>= 24 px or >= 19 px bold) >= 3:1, graphical
  elements >= 3:1. `qa_check.py` measures this against the real backdrop.
- **Size:** body >= 28 px at 1080 wide; captions >= 36 px; never below 22 px for anything that must
  be read.
- **Do not rely on colour alone:** pair colour with a label, icon, pattern or position.
- **Motion safety:** no more than 3 flashes per second; no strobing high-contrast patterns; avoid
  large rapid zooms.
- **Reading time:** words x 0.25 s + 0.4 s; minimum hold 0.8 s.
- **Safe areas:** keep text out of platform UI zones (9:16: top 12%, bottom 25%, right 6%).
- **Plain language:** short sentences, no jargon without a gloss.

## Code: contrast-safe text over imagery

```css
.caption {
  color: #f4f1ea;
  background: rgba(11, 14, 20, 0.72);   /* plate guarantees contrast over any backdrop */
  padding: 20px 28px;
  border-radius: 14px;
  font-size: 40px;
  line-height: 1.35;
}
```

```css
/* or a scrim behind the text block */
.scrim {
  position: absolute; inset: auto 0 0 0; height: 46%;
  background: linear-gradient(to top, rgba(11,14,20,.92), transparent);
}
```

## Code: focus and hierarchy for readability

```css
h1 { font-size: 132px; line-height: 1.0; letter-spacing: -0.035em; }
.sub { font-size: 40px; line-height: 1.45; color: #aab3c2; }   /* still >= 4.5:1 on #0b0e14 */
```

## Checking contrast quickly

```powershell
python scripts\qa_check.py --html poster.html --width 1080 --height 1350
# -> [qa] P1 low-contrast: contrast 2.9:1 (needs 4.5:1) for "Small print"
```

## Motion safety

- Cap flashes at 3 per second (a flash = a full-frame luminance change > 10%).
- Avoid full-screen high-contrast strobing entirely.
- Keep camera moves slow; no rapid zoom pulses.
- Provide a still poster frame (frame 0) that carries the message.

## Common mistakes

- Grey-on-grey "muted" text that fails 4.5:1.
- Thin 300-weight type at small sizes on a busy background.
- Text over a photo/gradient with no scrim or plate.
- Colour-only encoding (red vs green with no label).
- Text inside the platform UI zone on 9:16.
- Fast flashing transitions.

## Checklist

- [ ] Contrast measured and passing (body 4.5:1, large 3:1).
- [ ] Body >= 28 px at 1080 wide; captions >= 36 px.
- [ ] Colour never the only carrier of meaning.
- [ ] <= 3 flashes/second; no strobing.
- [ ] Read time respected for every text block.
- [ ] Text inside safe areas.
