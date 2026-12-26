/* code2vid component: physics — deterministic spring / gravity / bounce motion.
 *
 *   const s = C2V.physics.spring({ from: 0, to: 1, stiffness: 180, damping: 18 });
 *   window.__seek = (ms) => { el.style.transform = `scale(${s(ms / 1000 - 0.4)})`; };
 *
 * All functions are closed-form or fixed-step from t=0, so any frame can be rendered
 * in isolation (no integration state carried between frames).
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  // Damped harmonic oscillator, closed form. t is seconds since the motion started.
  function spring(opts) {
    const o = Object.assign({ from: 0, to: 1, stiffness: 170, damping: 16, mass: 1 }, opts || {});
    const w0 = Math.sqrt(o.stiffness / o.mass);
    const zeta = o.damping / (2 * Math.sqrt(o.stiffness * o.mass));
    return function (t) {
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
  }

  // Ballistic arc: returns {x, y} for a projectile launched at (x0,y0) with velocity.
  function projectile(opts) {
    const o = Object.assign({ x0: 0, y0: 0, vx: 400, vy: -700, gravity: 1800 }, opts || {});
    return function (t) {
      return { x: o.x0 + o.vx * t, y: o.y0 + o.vy * t + 0.5 * o.gravity * t * t };
    };
  }

  // Bounce with restitution: y position of a ball dropped from height h.
  function bounce(opts) {
    const o = Object.assign({ height: 400, gravity: 1800, restitution: 0.62, floor: 0 }, opts || {});
    return function (t) {
      let tt = t, h = o.height, v = 0;
      // Closed-form per-bounce segments (bounded loop, deterministic).
      for (let i = 0; i < 12; i++) {
        const fall = Math.sqrt((2 * h) / o.gravity);
        if (tt <= fall) {
          return o.floor + h - 0.5 * o.gravity * tt * tt;
        }
        tt -= fall;
        v = o.gravity * fall * o.restitution;
        const rise = v / o.gravity;
        if (tt <= rise) {
          return o.floor + v * tt - 0.5 * o.gravity * tt * tt;
        }
        tt -= rise;
        h = (v * v) / (2 * o.gravity);
        if (h < 1) return o.floor;
      }
      return o.floor;
    };
  }

  C2V.physics = { spring, projectile, bounce };
})(window);
