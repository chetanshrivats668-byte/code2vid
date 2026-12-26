# code2vid QA Checklist

Rendered code is not verified until you look at the pixels and check the file. Run this loop on every deliverable. The craft reasoning behind each item is in `quality-playbook.md`; the defect→fix table is in Section 5 there.

## 1. Inspection loop

1. **Render a draft** at final or near-final size.
2. **Look at it with the image-reading tool** — not just the code or file sizes.
   - Still: open the PNG/JPG. View it downscaled and, when text is small, inspect a crop or the full-resolution file.
   - Video: open the contact sheet for structure/continuity, then open **full-resolution key frames** at `t = 0`, each beat midpoint, and the final frame (`render_html.py ... --time <s> --out key-<label>.png`).
3. **List concrete defects**, each tied to an element and a fix ("subhead overlaps orb at 1080×1350 → move orb up 60px", not "looks off").
4. **Fix the highest-impact defect first**, re-render, and re-check the whole frame (fixes cause regressions: text may now collide, colors may drift).
5. **Stop** when no P0/P1 defect remains, or after 3 passes if improvement has plateaued — then report remaining weaknesses honestly instead of claiming polish you did not reach.

Severity guide:
- **P0 (blocking):** wrong size/duration, blank frames, clipped/missing text, broken characters (tofu), unreadable contrast, corrupted file, wrong aspect ratio, missing CTA.
- **P1 (should fix):** weak hierarchy, collisions/tangents, uneven spacing, lifeless linear motion, end frame not held, banding, off-palette colors, unsafe margins on 9:16.
- **P2 (nice to have):** extra texture, secondary motion, micro-alignment, icon consistency.

## 2. Technical checks (both)

- [ ] Files exist, non-zero size, open without errors.
- [ ] Image pixel dimensions equal `width × scale` by `height × scale` (stills) or `width × height` (video).
- [ ] Video width and height are even; codec is `h264`; pixel format is `yuv420p`; `faststart` applied.
- [ ] Video duration ≈ requested duration; frame count ≈ `fps × duration` (within ±1).
- [ ] Audio stream exists only if intended: `aac`, 48 kHz, not clipping, audible at sensible level; silent video has no audio stream.
- [ ] Contact sheet shows no blank, frozen, or out-of-order frames; frame file sizes don't collapse to near-zero (blank) or repeat identically for a moving shot.
- [ ] Source file and exact reproduce command are saved alongside the output.
- [ ] No absolute paths in the source that break when the folder moves (use relative paths for user assets).

## 3. Still image visual checklist

**Composition**
- [ ] One clear focal point; squinting still shows a clear reading order (hero → support → detail).
- [ ] Nothing important within 4% of the canvas edge; intentional bleed only for backgrounds/decor.
- [ ] 30–40% quiet/negative space; no dead empty corner and no overcrowded edge.
- [ ] Elements align to a grid or to each other; spacing between similar elements is equal (check the actual pixels, not just CSS values).
- [ ] Overlap/grouping is intentional: no accidental tangents, no text half-touching a shape boundary, no floating element that almost aligns.

**Type**
- [ ] Every string is verbatim from the brief, spelled correctly, with correct punctuation/typography.
- [ ] No clipped, overflowing, or hidden text; no single-word widows/orphans; no odd hyphenation.
- [ ] Fonts actually rendered (not fallback): glyph shapes/shared metrics look consistent; no tofu boxes.
- [ ] Hierarchy is obvious via size/weight/color; body copy is readable at 100%; headline readable at 200–300px thumbnail width.
- [ ] Contrast: body ≥ 4.5:1, large text ≥ 3:1 on the actual local backdrop.

**Color, light, finish**
- [ ] 3–5 core colors; accent occupies roughly 10%; near-black/off-white rather than pure extremes.
- [ ] Consistent light direction; shadows fall away from the light; highlight rim consistent.
- [ ] Gradient stops smooth, no visible banding; grain 2–4% (not noisy); vignette subtle.
- [ ] Stroke widths, radii, shadow styles consistent by component type.
- [ ] Visual has at least one content-specific detail (product shape, number, place, date) — not just generic decoration.

**At a glance**
- [ ] If this appeared in a feed next to professional work, would anything read as "auto-generated template"? Name the weakest element and why.

## 4. Video visual checklist

**Frame-level**
- [ ] Frame 0 works as a poster/thumbnail: composed, key context present, not blank or half-built.
- [ ] Each beat's midpoint looks like a finished composition, not just a transition moment.
- [ ] Final frame holds the hero/logo/CTA fully settled; checked at the actual final timestamp.
- [ ] All still-image checks above hold for the key frames (especially text collisions and contrast).

**Motion**
- [ ] Every entrance/exit uses an intentional ease; no default linear slide unless it is continuous ambient drift.
- [ ] Sibling elements stagger (40–120 ms) instead of entering as one block; overlapping action present.
- [ ] One main movement at a time; background motion is slow/low-contrast and never competes with text.
- [ ] Motion amplitude is tasteful (offsets ~20–90 px at 1080 wide, scale changes ~0.9–1.1), unless a deliberate full-screen transition.
- [ ] No mid-shot layout jumps, flicker, or elements reverting between frames (pure `__seek`).
- [ ] Text lands and stays stable long enough to read: words × 0.25 s + 0.4 s, minimum hold 0.8 s; CTA hold ≥ 1.2 s.
- [ ] Transitions are motivated (match cut/wipe/expand from the same visual system), 0.3–0.6 s.
- [ ] Fast motion is smooth (60 fps or shorter travel); no slideshow stutter at 30 fps.
- [ ] If a loop: frame at `t = end` matches `t = 0`; verify by comparing the two renders.

**Format safety**
- [ ] Text/logo inside safe area for the target format (9:16: top 12%, bottom 25%, right 6%).
- [ ] No more than 3 flashes per second; no strobing high-contrast patterns.
- [ ] Readability checked at phone size (roughly 30% zoom of a 1080×1920 frame).

**Audio (if present)**
- [ ] Starts/ends without clicks (fade in 0.1–0.3 s, fade out 0.4–0.8 s); no clipping; not louder than −1 dBTP.
- [ ] Accents align with visual beats; no abrupt cut before the video ends (script pads with silence).
- [ ] If no audio: that is expected and stated in the final reply — not described as a defect.

## 5. Iteration log (keep it short)

At the top of your working notes or as a comment in the source, record:

```
v1  P0: CTA clipped at right edge -> moved card left, reduced copy
    P1: flat look -> added grain 3%, radial glow, layered shadow
v2  P0: none. P1: title/ orb tangent at 1080x1350 -> lifted orb 48px
v3  P0/P1: none. Remaining P2: icon set slightly mixed stroke weight.
```

Use this log in the final reply: it supports an honest statement of what was checked and what trade-offs remain.

## 6. Delivery gate

Before sending the final reply:

- [ ] Delivered files are actually attached/present at the stated paths.
- [ ] Final message states deliverable specs (W×H, duration/fps, codec), where the source and reproduce command live, and any assumptions (invented copy, chosen palette, no audio).
- [ ] Claims match evidence: only say "verified" for checks you ran; mention the remaining P2 weaknesses if any.
- [ ] If something could not be verified (e.g., no way to view video in the environment, audio not auditioned), say so explicitly.

---

## 7. Automated QA (`scripts/qa_check.py`)

Run this before the visual pass — it catches the objective defects so your eyes can focus on taste.

```powershell
python "<skill-dir>\scripts\qa_check.py" --html poster.html --width 1080 --height 1350 --out poster.png
python "<skill-dir>\scripts\qa_check.py" --html teaser.html --width 1080 --height 1920 --duration 6 --out teaser.mp4
```

**What it checks (objective, no judgement):**

| Code | Severity | Meaning |
|---|---|---|
| `text-off-canvas` | P0 | a text rect leaves the canvas |
| `text-clipped` | P0 | text overflows its own box (`scrollWidth/Height`) |
| `blank-frame` | P0 | a sampled frame is one flat colour |
| `nothing-moves` | P0 | every sampled frame is identical |
| `not-deterministic` | P0 | the same time rendered twice differs |
| `js-error` | P0 | `pageerror`, `console.error`, or `__seek` threw |
| `missing-asset` | P0 | an image/file failed to load |
| `missing-output` | P0 | the rendered file does not exist |
| `wrong-size` | P0/P1 | output dimensions do not match the request |
| `wrong-duration` | P0/P1 | duration or frame count off |
| `text-overlap` | P1 | two text boxes overlap > 15% of the smaller |
| `text-too-small` | P1 | text below 2.2% of the short side |
| `safe-area` | P1 | text outside the 9:16 safe area |
| `low-contrast` | P1 | measured WCAG ratio below 4.5:1 (body) / 3:1 (large) |
| `network-blocked` | P1 | an external request was blocked |
| `wrong-fps` / `wrong-codec` / `audio-missing` | P1 | container facts |
| `frozen-frames` | P2 | identical consecutive samples (fine if a deliberate hold) |

**How contrast is measured:** the page is rendered once, then all text is made transparent and the
frame is rendered again. The median backdrop colour under each text rect is sampled and compared
with the computed text colour (blended by opacity). That is a real measurement against the real
backdrop, not a guess from the CSS.

**Exit codes:** 0 = no P0 (and no P1 with `--strict`), 1 = blocking issue found.

**Flags:** `--json` (machine report), `--strict`, `--no-contrast`, `--times "0,1.5,3"`,
`--duration`, `--samples`, `--safe-area/--no-safe-area`, `--expect-audio`, `--quiet`.

**Bounded loop:** fix every P0, then the highest-impact P1, re-render, re-run. Stop when clean or
after 3 passes. The script never judges taste — that is still your job (sections 3-4).
