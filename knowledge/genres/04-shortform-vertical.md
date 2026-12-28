# Genre 04 — Short-Form Vertical (Reels / Shorts / TikTok)

**Audience & expectations.** Thumb-scrolling viewers; the first second decides
everything. They expect a hook, one idea, fast pacing, captions, and a loop.

**Visual style.** 9:16, big type, high contrast, one focal point per frame,
motion every 0.5-1.5 s, captions burned in (most watch muted).

**Structure (6-15 s).** 0-1 s hook (visual + 3-5 word text) → 1-4 s the idea →
4-8 s proof/payoff → 8-10 s CTA or loop back to frame 0.

**Shots & camera.** Fast cuts (0.5-1.5 s), punch-ins on the subject, whip pans
between beats; vertical framing with the subject in the upper 60%.

**Rhythm & transitions.** Cut on the beat; 1-2 whip/zoom transitions max; loop
the last frame into the first.

**Typography.** Bold sans, 3-6 words per line, 2-3 lines max, centered in the
upper-middle; safe areas: top 12%, bottom 25%, right 6%.

**Palette.** High contrast, one accent; text with outline or box for legibility.

**Audio.** Trending-style beat or synthesized pulse; SFX on cuts; −14 LUFS;
captions mandatory.

**Effects.** Punch-in zooms, shake on accents, flash on the drop; keep ≤ 3
flashes/second.

**Amateur mistakes.** Slow intro; tiny text; text under the UI (bottom 25%);
no captions; 10 ideas in 8 seconds; no loop.

**Improve.** Move the hook to frame 0; cut text to 3-6 words; add captions;
make the last frame match the first; check safe areas on a phone mockup.

**Implementation.**

```powershell
python scripts\render_html.py --html short.html --out short.mp4 --width 1080 --height 1920 `
  --fps 30 --duration 8 --mode professional --contact-sheet sheet.jpg --key-frames keys
python scripts\qa_check.py --html short.html --width 1080 --height 1920 --duration 8 --out short.mp4
```

```js
const BEATS = { hook: 0.0, idea: 1.0, proof: 4.0, cta: 7.0 };
// loop-safe: last frame equals frame 0
const loop = (t) => (t % 8) / 8;
```

Captions: `scripts/subtitles.py convert subs.srt --out subs.ass --width 1080 --height 1920`
with `margin_v: 480` (above the bottom 25%).
