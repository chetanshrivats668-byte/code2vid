# Quality guide

Contents: design decisions, composition, color, type, depth and finish, video timing, motion,
sound, export, review list, weak and strong examples.

The most common failure of code-made visuals is that they look like a web page or a slide:
centered text, flat background, evenly sized boxes, everything fading in at once. Design a
frame from a film or a printed poster instead.

## Design decisions (make these before coding)

- **One idea per frame.** Name the single thing the viewer should see first.
- **Pick a visual concept from the subject.** A coffee ad can be built from steam, rings left
  by a cup and roast colors. A logistics explainer can be built from routes on a map. A
  concept is what stops the result looking like a generic template.
- **Commit to a style** (editorial, swiss grid, neon, paper cut, blueprint, flat cartoon) and
  keep every element in it.

## Composition

- Keep a margin of at least 8% of the short side. In 9:16, keep text out of the top 14% and
  bottom 20%, where app buttons and captions sit.
- Align to a grid. Prefer an off-center focal point (thirds) over centering everything.
- Make size differences large. The headline should be at least 3x the body size.
- Leave empty space around the focal point. Group related things; separate unrelated ones.
- Fill the frame on purpose: large shapes may bleed off the edges, text may not.

## Color

- One dominant color, one supporting, one accent. Use the accent on under 10% of the area.
- Body text needs a contrast ratio of at least 4.5:1, large text 3:1.
- Tint neutrals toward the palette instead of pure black, white or grey.
- Gradients between nearby hues look richer than between opposites, which turn muddy.

## Type

- At most two families. Use a strong weight contrast (800 against 400).
- At 1080p: headline 90-180px, subhead 48-64px, body at least 36px. On 1080x1920 go larger.
- Headlines: line-height 1.0-1.1, letter-spacing about -0.02em. Body: 1.35-1.5.
- Break headlines by meaning and avoid a single word on the last line.
- Ship font files in the project and load them with `@font-face`. A missing font silently
  falls back and changes the whole look. Check that the script (Hindi, Arabic, Chinese and so
  on) has glyphs in the chosen font.

## Depth and finish (what separates good from flat)

- Build three layers: background (gradient, pattern or scenery), subject, foreground accents.
- Choose one light direction and keep highlights and shadows consistent with it.
- Use soft, layered shadows: a tight dark one plus a wide faint one.
- Add subtle texture such as grain or a vignette. If you notice it as an effect, reduce it.
- Draw real illustrations with SVG paths and grouped shapes. Do not use emoji as artwork.

## Video timing

- Structure: hook (first 2 seconds, show the most striking thing), development, payoff, hold.
- One new idea every 2-4 seconds. Cut or transform; do not leave a static slide for long.
- Text stays readable for about 0.4s per word, at least 1.5s, after it has finished entering.
- End on a still-readable final frame for at least 1.5s.
- Frame 0 is often the thumbnail, so avoid starting on an empty screen.

## Motion

- Ease everything. Entrances ease out, exits ease in, travel eases in and out. Linear motion
  is only for constant things such as drifting particles or rotation.
- Durations: small elements 0.2-0.4s, large ones 0.5-0.9s, camera moves 2s or more.
- Stagger related items by 0.05-0.12s so the eye can follow.
- Move more than opacity: add position, scale, mask reveals, path drawing
  (`stroke-dashoffset`) or shape morphs.
- Keep something alive during holds: a slow push-in (scale 1.00 to 1.04) or drifting layers.
- Carry one element from each scene into the next so transitions feel connected.
- Parallax: nearer layers move faster than distant ones.
- Exit what is finished before bringing in what is next, so the frame never gets crowded.
- Do not flash large areas more than three times a second.

## Sound

Add audio only from a file the user supplies or one you synthesize yourself. Put visual hits
on musical beats. Say clearly if the video is silent.

## Export

- Video: 30 fps for most uses, 60 for fast UI motion. Use `--motion-blur 4` for final renders
  with fast movement (it takes about 4x longer).
- Images: `--scale 2` for print or retina. Use PNG for flat graphics and text.
- Use `--supersample 2` if thin lines or small canvas shapes look jagged.
- GIF only for short, small, flat-color loops. Otherwise use MP4.

## Review list (look at the rendered frames and answer honestly)

1. Squint at it: is the intended focal point still the first thing seen?
2. Is every word correct, readable at phone size and fully inside the safe area?
3. Do edges, baselines and spacing line up? Does any line or shape cut through text? (`--check`
   does not catch this.)
4. Does it look designed for this subject, or could any topic be pasted into it?
5. Is any area accidentally empty or crowded?
6. Video: does something change every few seconds, and can each text be read in time?
7. Video: does any frame in the middle of a transition look broken or overlapped?

Name the three weakest things, fix them, and render again. Stop when a revision no longer
makes a visible difference.

## Weak and strong

| Request | Weak | Strong |
|---|---|---|
| Sale poster | Centered "SALE 50% OFF" on a purple gradient | A huge "50" bleeding off one edge, product shape overlapping it, details on a small grid |
| Explainer | Bullet points fading in one by one | One diagram that builds and transforms as each step is narrated on screen |
| Logo intro | Logo fades in | The logo assembles from shapes drawn from the brand, settles, then a light sweeps across |
