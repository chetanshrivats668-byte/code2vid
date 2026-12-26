# Motion Graphics

## Rules that matter

- **Beat structure:** establish -> hero enters -> supporting copy -> detail -> CTA hold.
- **Frame 0 is the poster frame.** Compose it fully; feeds autoplay muted.
- **Hold the end** >= 1.2 s (2 s is better for 6-8 s clips).
- **Duration discipline:** social/teaser 5-8 s, explainers 10-25 s. Every 0.5 s should change
  something visible or be a deliberate readable hold.
- **FPS:** 30 default; 60 for fast camera moves, particles or fast type. Never below 24.
- **Read time:** words x 0.25 s + 0.4 s settle. Minimum hold 0.8 s; CTA >= 1.2 s.
- **One hero move at a time.** Background motion is slow and low-contrast.
- **Transitions 0.3-0.6 s**, motivated by the same visual system.

## Code: beat table + seek

```js
const DURATION = 6;
const BEATS = { heroIn: 0.3, copyIn: 1.4, detailIn: 2.6, ctaIn: 3.8, hold: 4.6 };

window.__seek = (ms) => {
  const t = ms / 1000;
  const hero = easeOutExpo(seg(t, BEATS.heroIn, BEATS.heroIn + 0.8));
  orb.style.transform = `translateY(${(1 - hero) * 60}px) scale(${0.94 + 0.06 * hero})`;
  orb.style.opacity = 0.55 + 0.45 * hero;

  const copy = easeOutExpo(seg(t, BEATS.copyIn, BEATS.copyIn + 0.7));
  headline.style.opacity = copy;
  headline.style.transform = `translateY(${(1 - copy) * 40}px)`;

  const cta = easeOutBack(seg(t, BEATS.ctaIn, BEATS.ctaIn + 0.5));
  ctaEl.style.opacity = Math.min(1, cta);
  ctaEl.style.transform = `translateX(-50%) scale(${0.9 + 0.1 * cta})`;

  stage.style.transform = `scale(${1 + 0.05 * seg(t, 0, DURATION)})`;
};
window.__seek(0);
```

## Kinetic typography patterns

| Pattern | How | When |
|---|---|---|
| mask reveal | line in `overflow:hidden`, child `translateY(105% -> 0)` | headlines, editorial |
| char stagger | split chars, rise + fade, 20-40 ms apart | short punchy words |
| tracking-in | `letter-spacing` +0.35em -> target, fade | cinematic titles |
| scale settle | 0.94 -> 1 with fade | product names, logos |
| typewriter | substring by time | code, terminal, dialogue |

One pattern per piece, maybe two. Reading order = reveal order (top->bottom).

## Safe areas

| Format | Canvas | Keep critical content inside |
|---|---|---|
| Landscape | 1920x1080 | 5% margin |
| Square | 1080x1080 | 6-8% margin |
| Vertical feed | 1080x1920 | top 12%, bottom 25%, right 6% |
| Story | 1080x1920 | top 14%, bottom 20% |

## Looping clips

If the brief says loop: state at t=0 and t=end must match exactly. Use periodic motion whose sine
phases complete whole cycles, and verify by comparing the first and last frames.

## Common mistakes

- Dead air (nothing changes for > 1 s without a readable reason).
- Ending on a mid-transition frame.
- Text that appears and disappears before it can be read.
- More than 3 flashes per second (also an accessibility problem).
- Random spins/flips between scenes.
- Different palette/type per scene (breaks continuity).

## Checklist

- [ ] Beat table in the source; every beat has a visible change.
- [ ] Frame 0 composed; final frame held >= 1.2 s.
- [ ] Read time respected for every text block.
- [ ] One hero move at a time; background quiet.
- [ ] Transitions motivated, 0.3-0.6 s.
- [ ] Safe areas respected; no strobing.
