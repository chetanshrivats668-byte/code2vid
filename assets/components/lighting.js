/* code2vid component: lighting — cinematic light helpers (shafts, vignette, rim light).
 *
 *   const light = C2V.lighting({ canvas: '#light', kind: 'shafts', color: '#ffd9a0', origin: [0.2, -0.1] });
 *   window.__seek = (ms) => light.draw(ms / 1000);
 *
 *   C2V.lighting.vignette('#stage', 0.16);          // CSS radial vignette overlay
 *   C2V.lighting.rim('#card', '#ffffff', 0.18);     // 1px inner top highlight
 *
 * One light direction per frame. Highlights on the light side, shadows opposite.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function lighting(opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, kind: 'shafts', color: '#ffd9a0', origin: [0.5, -0.15],
      rays: 7, spread: 0.5, alpha: 0.12, seed: 1, speed: 0.4,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const rand = core.rng(o.seed);
    const phases = Array.from({ length: o.rays }, () => rand() * Math.PI * 2);

    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      const ox = W * o.origin[0], oy = H * o.origin[1];
      if (o.kind === 'shafts') {
        ctx.globalCompositeOperation = 'lighter';
        for (let i = 0; i < o.rays; i++) {
          const a = Math.PI / 2 + (i - (o.rays - 1) / 2) * (o.spread / o.rays) * 2
            + Math.sin(t * o.speed + phases[i]) * 0.015;
          const w = 0.02 + (i % 3) * 0.012;
          const flick = 0.6 + 0.4 * Math.sin(t * o.speed * 1.7 + phases[i]);
          ctx.globalAlpha = o.alpha * flick;
          const g = ctx.createLinearGradient(ox, oy, ox + Math.cos(a) * H * 1.6, oy + Math.sin(a) * H * 1.6);
          g.addColorStop(0, o.color);
          g.addColorStop(1, 'transparent');
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.moveTo(ox, oy);
          ctx.lineTo(ox + Math.cos(a - w) * H * 2, oy + Math.sin(a - w) * H * 2);
          ctx.lineTo(ox + Math.cos(a + w) * H * 2, oy + Math.sin(a + w) * H * 2);
          ctx.closePath();
          ctx.fill();
        }
        ctx.globalCompositeOperation = 'source-over';
        ctx.globalAlpha = 1;
      } else if (o.kind === 'bloom') {
        const r = Math.max(W, H) * 0.55;
        const g = ctx.createRadialGradient(ox, oy, 0, ox, oy, r);
        g.addColorStop(0, o.color);
        g.addColorStop(1, 'transparent');
        ctx.globalAlpha = o.alpha * (0.85 + 0.15 * Math.sin(t * o.speed));
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, W, H);
        ctx.globalAlpha = 1;
      }
    }
    return { draw, canvas: cv };
  }

  lighting.vignette = function (target, strength) {
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const s = strength === undefined ? 0.16 : strength;
    const v = document.createElement('div');
    v.style.cssText = 'position:absolute;inset:0;pointer-events:none;' +
      `background:radial-gradient(120% 100% at 50% 45%, transparent 45%, rgba(0,0,0,${s}) 100%);`;
    el.appendChild(v);
    return v;
  };

  lighting.rim = function (target, color, alpha) {
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const c = color || '#ffffff';
    const a = alpha === undefined ? 0.18 : alpha;
    el.style.boxShadow = `inset 0 1px 0 ${c}${Math.round(a * 255).toString(16).padStart(2, '0')}, ` +
      (el.style.boxShadow || '');
    return el;
  };

  C2V.lighting = lighting;
})(window);
