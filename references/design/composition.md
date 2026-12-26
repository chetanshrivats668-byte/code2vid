# Composition & Visual Hierarchy

## Rules that matter

- **One focal point.** The eye hits one thing first: biggest contrast, largest scale, only accent
  colour, or the only face-like shape. Two competing heroes read as noise.
- **Three weight levels max:** hero (40-65% of visual weight), support (20-40%), detail (<= 15%).
  Scale jumps of ~2x read as hierarchy; 1.2x reads as a mistake.
- **Margins:** keep key text and logos 5-8% inside the edge. Only backgrounds and decorative shapes
  may bleed. Nothing important within 4% of an edge.
- **Negative space is a feature:** aim for 30-40% quiet area.
- **One alignment axis.** Left-aligned editorial or centred poster — pick one and commit.
- **Placement with intent:** focal point near a rule-of-thirds intersection, or on a strong diagonal.
  Text block opposite the visual mass to balance it.
- **Group with proximity:** related items close, unrelated groups 2-3x further apart.
- **Depth:** background (atmosphere) -> midground (hero) -> foreground (type/cards). Overlap 1-2
  elements across layers; flat non-overlapping layouts look like slideshows.

## Code: a reliable poster skeleton

```html
<div id="stage">
  <div class="bg"></div>        <!-- gradient + glow + texture -->
  <div class="hero"></div>      <!-- the one object, 50-65% of the frame -->
  <div class="copy">            <!-- headline + subhead, opposite the hero mass -->
    <p class="label">SMALL BATCH · 2026</p>
    <h1>Slow roast.<br>Loud character.</h1>
    <p class="sub">Ember &amp; Oak — roasted in small batches.</p>
  </div>
  <div class="cta">Shop the roast</div>
</div>
```

```css
#stage { position: relative; width: 1080px; height: 1350px; overflow: hidden; }
.bg    { position: absolute; inset: 0; }
.hero  { position: absolute; left: 300px; top: 150px; width: 480px; height: 480px; }
.copy  { position: absolute; left: 84px; top: 760px; width: 912px; }   /* 84px = 7.8% margin */
.cta   { position: absolute; left: 84px; bottom: 96px; }
```

## Reading order

Design the order you want the eye to travel, then enforce it with contrast and scale:

1. Hero object (largest, brightest, or only accent).
2. Headline (largest type, highest contrast).
3. Subhead / supporting detail.
4. CTA or footnote.

If two elements tie for "most contrast", reduce one.

## Common mistakes

- Everything centred and equally sized (the "slide" look).
- Equal-weight cards in a row with no hero.
- Text block and hero on the same side, leaving a dead corner.
- Decorative lines, chips and icons that guide the eye nowhere.
- Elements that almost align (2-6 px off) — looks like a bug, not a choice.
- Filling the frame edge-to-edge with content.

## Checklist

- [ ] Squint at 25%: one obvious focal point, clear reading order.
- [ ] Nothing important within 4% of the edge.
- [ ] 30-40% quiet space; no dead corner, no overcrowded edge.
- [ ] Every element aligns to a grid line or another element's edge.
- [ ] At least one overlap across depth layers.
- [ ] Delete test: remove anything that does not guide the eye, group content, or carry meaning.
