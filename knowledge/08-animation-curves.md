# 08 — Animation Curves

**Objective.** Make motion feel intentional: choose the right easing curve,
spring or anticipation for every move, and represent it as editable keyframes
rather than arbitrary per-frame positions.

## Theory

Real objects accelerate and decelerate; nothing starts or stops instantly.
Easing curves encode that physics. A graph-editor view: time on X, progress on Y.
Linear is mechanical; ease-out feels responsive; ease-in feels heavy; springs
overshoot and settle; anticipation pulls back before a move.

## Selection criteria

| Curve | Feel | Use for | Avoid for |
|---|---|---|---|
| `linear` | mechanical, constant | progress bars, marquees, loops | entrances, UI |
| `outCubic` / `outQuart` | quick start, soft stop | UI enters, text reveals | exits |
| `outExpo` | very fast start, long settle | hero reveals, snappy pops | slow drifts |
| `inCubic` / `inExpo` | slow start, fast end | exits, drops, falls | entrances |
| `inOutCubic` / `inOutSine` | smooth both ends | camera moves, transitions | snappy UI |
| `outBack` | overshoots then settles | logo pops, badges | serious content |
| `inBack` | winds up backwards | exits, launches | entrances |
| `outElastic` | springy oscillation | playful accents | professional UI |
| `spring` (damped) | physical settle | objects landing, cards | text |
| `criticallyDamped` | fast, no overshoot | camera, panels | bouncy accents |
| `anticipate(p, a)` | pulls back first | wind-up before a move | exits |
| `overshoot(p, a)` | passes target, returns | emphasis | calm content |

## Inputs

A property to animate (transform, opacity, scale, rotation, path), a start and
end value, a duration, and the curve. All curves are pure functions of progress
`p ∈ [0,1]` — deterministic, seekable, editable.

## Math

- Cubic Bezier: `B(u) = 3(1−u)²u·P1 + 3(1−u)u²·P2 + u³`; solve X for time, read Y.
- Damped spring: `x(t) = 1 − e^(−ζω₀t)(cos(ω_d t) + (ζω₀/ω_d) sin(ω_d t))`,
  `ω₀ = √(k/m)`, `ζ = c / (2√(km))`; ζ < 1 overshoots, ζ ≥ 1 does not.
- Critically damped: `x(t) = 1 − e^(−ωt)(1 + ωt)`.
- Anticipation: `p − a·sin(πp)(1−p)`; overshoot: `p + a·sin(πp)(1−p)`.
- Speed check: `speedAt(curve, p, distance, duration)` in `timeline.js`.

## Workflow

1. Decide the motion's intent: enter, exit, move, emphasis, settle.
2. Pick the curve from the table; set duration (enters 0.5-0.8 s, exits 0.25-0.4 s).
3. Stagger siblings 40-120 ms (`enter(t, start, dur, i, stagger)`).
4. Animate `transform` and `opacity` only (GPU-friendly, no layout thrash).
5. Inspect frames at 0%, 25%, 50%, 75%, 100% of the move; check for abrupt starts.
6. Tune with `speedAt` if a move feels too fast or too slow.

## Code

```js
const { ease, seg, enter, spring, anticipate, overshoot } = C2V.core;
// entrance: outExpo, 0.7 s, staggered 90 ms
el.style.opacity = enter(t, 0.4, 0.7, i, 0.09);
el.style.transform = `translateY(${(1 - enter(t, 0.4, 0.7, i, 0.09)) * 24}px)`;
// spring settle for a card
const s = spring({ from: 0.9, to: 1, stiffness: 180, damping: 18 });
card.style.transform = `scale(${s(t - 0.6)})`;
// anticipation on a launch
const p = anticipate(seg(t, 1.0, 1.6), 0.12);
rocket.style.transform = `translateY(${-p * 300}px)`;
```

Editable keyframe representation (graph-editor style):

```json
{"property": "opacity", "keys": [
  {"t": 0.0, "v": 0, "ease": "outExpo"},
  {"t": 0.6, "v": 1, "ease": "linear"}
]}
```

## Parameters

- Enters: `outExpo`/`outCubic` 0.5-0.8 s. Exits: `inCubic`/`inExpo` 0.25-0.4 s.
- Moves: `inOutCubic`/`inOutSine` 0.4-0.8 s. Camera: `inOutSine` over the full shot.
- Stagger: 40-120 ms; more than 5 items → 40-60 ms.
- Spring: stiffness 120-220, damping 14-22 (ζ ≈ 0.5-0.8 for a soft overshoot).
- Overshoot amount: 0.08-0.15; more reads cartoonish.

## Best practices

- One hero move at a time; secondary motion follows the hero.
- Ease everything; linear only for loops and progress.
- Match curve to mass: heavy objects ease in slowly, light objects snap.
- Keep durations consistent across similar elements (same enter = same curve).

## Amateur mistakes

- Linear entrances (robotic), or no easing at all.
- Bouncing on every element (unmotivated elastic).
- Different durations for identical components.
- Animating `left/top/width` instead of `transform` (jank, layout cost).
- Overshoot on text (illegible mid-move).

## Failure detection

- Frame 0 of a move shows a jump (curve starts at non-zero).
- Motion stops abruptly (no ease-out) or starts abruptly (no ease-in).
- Two elements move with different curves in the same group.
- The contact sheet shows the element at the same position in consecutive frames (stalled).

## Corrections

| Problem | Fix |
|---|---|
| Robotic | switch linear → outExpo/outCubic |
| Too bouncy | lower overshoot / raise damping |
| Too slow | shorten duration 20-30% or use outExpo |
| Stalled start | add anticipation or start the move earlier |
| Jitter | animate transform only; avoid sub-pixel layout changes |

## Checklist

- [ ] Every animated property uses an explicit curve
- [ ] Enters/exits use the standard durations
- [ ] Stagger applied to sibling groups
- [ ] Frames at 0/25/50/75/100% inspected
- [ ] No linear entrances; no unmotivated bounce

## Acceptance criteria

Motion reads as physical and deliberate; a designer could open the keyframe
table and change any curve without touching the rest of the code.

## Cross-references

`assets/components/timeline.js` (`ease`, `spring`, `anticipate`, `overshoot`),
`assets/components/physics.js`, `references/design/animation-principles.md`,
`references/quality-playbook.md` (easing table).

## Sources

- Robert Penner easing equations; CSS `cubic-bezier` timing functions.
- Damped harmonic oscillator (standard physics); code2vid `timeline.js`.
