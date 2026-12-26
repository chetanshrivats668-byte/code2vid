/* code2vid component: timeline (core helpers + beat engine)  [load this FIRST]
 *
 *   <script src="/__skill__/components/timeline.js"></script>
 *   const { clamp, seg, lerp, ease, rng, enter, beats } = C2V.core;
 *
 * Everything here is a pure function of time, so frames are deterministic.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const seg = (t, a, b) => (b === a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));
  const lerp = (a, b, p) => a + (b - a) * p;
  const mix = (t, a, b, from, to) => lerp(from, to, seg(t, a, b));

  const ease = {
    linear: (x) => x,
    outExpo: (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
    inExpo: (x) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10)),
    inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    outCubic: (x) => 1 - Math.pow(1 - x, 3),
    inCubic: (x) => x * x * x,
    outQuint: (x) => 1 - Math.pow(1 - x, 5),
    inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
    outBack: (x) => {
      const c1 = 1.4, c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    },
  };

  // Cubic-Bezier progress curve matching CSS timing-function control points.
  const cubicBezier = (x1, y1, x2, y2) => {
    if (x1 < 0 || x1 > 1 || x2 < 0 || x2 > 1) {
      throw new RangeError('cubicBezier x control points must be in [0, 1]');
    }
    const curve = (u, a, b) => 3 * (1 - u) * (1 - u) * u * a +
      3 * (1 - u) * u * u * b + u * u * u;
    return (x) => {
      x = clamp(x);
      let lo = 0, hi = 1, u = x;
      for (let i = 0; i < 18; i++) {
        const cx = curve(u, x1, x2);
        if (Math.abs(cx - x) < 1e-6) break;
        if (cx < x) lo = u; else hi = u;
        u = (lo + hi) / 2;
      }
      return curve(u, y1, y2);
    };
  };

  // Approximate physical speed for an eased movement, in units per second.
  const speedAt = (progressFn, progress, distance, duration, step = 0.001) => {
    if (!(duration > 0)) return 0;
    const a = clamp(progress - step), b = clamp(progress + step);
    if (a === b) return 0;
    return ((progressFn(b) - progressFn(a)) / (b - a)) * distance / duration;
  };
  const velocity = { bezier: cubicBezier, speedAt };

  // Seeded PRNG (mulberry32): same seed -> same sequence on every machine and frame.
  const rng = (seed) => {
    let s = seed >>> 0;
    return () => {
      s = (s + 0x6D2B79F5) >>> 0;
      let x = Math.imul(s ^ (s >>> 15), 1 | s);
      x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  };

  // Staggered entrance: eased 0..1 progress for sibling i.
  const enter = (t, start, dur = 0.7, i = 0, stagger = 0.09, fn = ease.outExpo) =>
    fn(seg(t, start + i * stagger, start + i * stagger + dur));

  const exit = (t, start, dur = 0.35, fn = ease.inExpo) => fn(seg(t, start, start + dur));

  // Beat engine: beats({ heroIn: 0.3, copyIn: 1.4, ctaIn: 2.8 })
  const beats = (map) => ({
    map,
    at: (name) => map[name] || 0,
    p: (t, name, dur = 0.7, fn = ease.outExpo) => fn(seg(t, map[name] || 0, (map[name] || 0) + dur)),
    all: (t, duration) => seg(t, 0, duration),
  });

  C2V.core = { clamp, seg, lerp, mix, ease, velocity, rng, enter, exit, beats };
  C2V.timeline = C2V.core;
})(window);
