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
    outQuart: (x) => 1 - Math.pow(1 - x, 4),
    inQuart: (x) => x * x * x * x,
    inOutQuart: (x) => (x < 0.5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2),
    outQuint: (x) => 1 - Math.pow(1 - x, 5),
    inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
    outCirc: (x) => Math.sqrt(1 - Math.pow(x - 1, 2)),
    inCirc: (x) => 1 - Math.sqrt(1 - Math.pow(x, 2)),
    outBack: (x) => {
      const c1 = 1.4, c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    },
    inBack: (x) => {
      const c1 = 1.70158, c3 = c1 + 1;
      return c3 * x * x * x - c1 * x * x;
    },
    inOutBack: (x) => {
      const c1 = 1.70158, c2 = c1 * 1.525;
      return x < 0.5
        ? (Math.pow(2 * x, 2) * ((c2 + 1) * 2 * x - c2)) / 2
        : (Math.pow(2 * x - 2, 2) * ((c2 + 1) * (x * 2 - 2) + c2) + 2) / 2;
    },
    outElastic: (x) => {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      const c4 = (2 * Math.PI) / 3;
      return Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * c4) + 1;
    },
    inElastic: (x) => {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      const c4 = (2 * Math.PI) / 3;
      return -Math.pow(2, 10 * x - 10) * Math.sin((x * 10 - 10.75) * c4);
    },
    inOutElastic: (x) => {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      const c5 = (2 * Math.PI) / 4.5;
      return x < 0.5
        ? -(Math.pow(2, 20 * x - 10) * Math.sin((20 * x - 11.125) * c5)) / 2
        : (Math.pow(2, -20 * x + 10) * Math.sin((20 * x - 11.125) * c5)) / 2 + 1;
    },
  };

  // Anticipation: pulls slightly backward before moving forward (use on wind-ups).
  const anticipate = (p, amount = 0.12) => p - amount * Math.sin(p * Math.PI) * (1 - p);
  // Overshoot: passes the target then settles (use on snappy UI/logo pops).
  const overshoot = (p, amount = 0.12) => p + amount * Math.sin(p * Math.PI) * (1 - p);
  // Critically damped spring (no overshoot): closed form, deterministic.
  const criticallyDamped = (opts) => {
    const o = Object.assign({ from: 0, to: 1, omega: 12 }, opts || {});
    return (t) => {
      if (t <= 0) return o.from;
      const x = 1 - Math.exp(-o.omega * t) * (1 + o.omega * t);
      return o.from + (o.to - o.from) * x;
    };
  };
  // Under-damped spring (overshoots then settles): closed form, deterministic.
  const spring = (opts) => {
    const o = Object.assign({ from: 0, to: 1, stiffness: 170, damping: 16, mass: 1 }, opts || {});
    const w0 = Math.sqrt(o.stiffness / o.mass);
    const zeta = o.damping / (2 * Math.sqrt(o.stiffness * o.mass));
    return (t) => {
      if (t <= 0) return o.from;
      let x;
      if (zeta < 1) {
        const wd = w0 * Math.sqrt(1 - zeta * zeta);
        x = 1 - Math.exp(-zeta * w0 * t) * (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t));
      } else {
        x = 1 - Math.exp(-w0 * t) * (1 + w0 * t);
      }
      return o.from + (o.to - o.from) * x;
    };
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

  C2V.core = { clamp, seg, lerp, mix, ease, velocity, rng, enter, exit, beats,
               anticipate, overshoot, spring, criticallyDamped };
  C2V.timeline = C2V.core;
})(window);
