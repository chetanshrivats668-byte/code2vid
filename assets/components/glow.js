/* code2vid component: glow — bloom / glow helpers for DOM and canvas.
 *
 *   const g = C2V.glow('#orb', { color: '#d6ff3f', blur: 90, spread: 0.35 });
 *   window.__seek = (ms) => g.set(0.6 + 0.4 * Math.sin(ms / 700));   // 0..1 intensity
 *
 *   C2V.glow.radial(ctx, x, y, r, color, alpha)   // canvas radial bloom
 *   C2V.glow.text(el, color, blur)                // text-shadow glow
 *
 * Rule: 1-2 glowing accents per frame. Everything glowing = nothing glows.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function glow(target, opts) {
    const o = Object.assign({ color: '#ffffff', blur: 80, spread: 0.3, inset: false }, opts || {});
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    return {
      set(intensity) {
        const i = Math.max(0, Math.min(1, intensity));
        const b = o.blur * i;
        const s = o.spread * i;
        el.style.filter = `drop-shadow(0 0 ${b}px ${o.color}) drop-shadow(0 0 ${b * 2.2}px ${o.color})`;
        el.style.opacity = String(0.55 + 0.45 * i);
        if (s > 0) el.style.setProperty('--glow-spread', String(s));
      },
      el,
    };
  }

  glow.radial = function (ctx, x, y, r, color, alpha) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, 'transparent');
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  };

  glow.text = function (el, color, blur) {
    el.style.textShadow = `0 0 ${blur}px ${color}, 0 0 ${blur * 2}px ${color}`;
  };

  C2V.glow = glow;
})(window);
