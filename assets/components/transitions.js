/* code2vid component: transitions — motivated scene transitions between two layers.
 *
 *   const tr = C2V.transition('#sceneA', '#sceneB', { kind: 'wipe', color: '#d6ff3f' });
 *   window.__seek = (ms) => tr.apply(ms / 1000, 2.4, 0.5);   // t, start, dur
 *
 * kinds: 'wipe' (accent bar sweeps), 'iris' (circle expands from a point),
 *        'slide' (B slides over A), 'crossfade' (opacity), 'matchcut' (accent shape
 *        expands to fill, then reveals B), 'whip' (fast directional slide with blur),
 *        'zoom' (A pushes in while B settles from 0.85), 'light' (accent light-leak
 *        flash over a crossfade), 'morph' (accent shape morphs to fill, then reveals B).
 * 0.3-0.6 s; keep the same visual system. A straight cut is often better than any
 * of these — use a transition only when it carries meaning (time, place, energy).
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.transition = function (a, b, opts) {
    const core = C2V.core;
    const o = Object.assign({ kind: 'wipe', color: '#d6ff3f', origin: [0.5, 0.5], direction: 'left' }, opts || {});
    const A = typeof a === 'string' ? document.querySelector(a) : a;
    const B = typeof b === 'string' ? document.querySelector(b) : b;
    B.style.opacity = '0';
    B.style.pointerEvents = 'none';
    // Optional overlay layer for light-leak / morph transitions.
    let overlay = null;
    if (o.kind === 'light' || o.kind === 'morph') {
      overlay = document.createElement('div');
      overlay.style.cssText = 'position:absolute;inset:0;pointer-events:none;opacity:0;z-index:50;';
      if (o.kind === 'light') {
        overlay.style.background =
          `radial-gradient(circle at ${o.origin[0] * 100}% ${o.origin[1] * 100}%, ${o.color} 0%, transparent 70%)`;
      } else {
        overlay.style.background = o.color;
        overlay.style.borderRadius = '50%';
        overlay.style.transformOrigin = `${o.origin[0] * 100}% ${o.origin[1] * 100}%`;
      }
      (B.parentElement || document.body).appendChild(overlay);
    }

    return {
      apply(t, start, dur = 0.5) {
        const raw = core.seg(t, start, start + dur);
        const p = core.ease.inOutCubic(raw);
        if (o.kind === 'crossfade') {
          B.style.opacity = String(p);
          B.style.clipPath = 'none';
          B.style.transform = 'none';
        } else if (o.kind === 'slide') {
          B.style.opacity = '1';
          B.style.clipPath = 'none';
          B.style.transform = `translateX(${(1 - p) * 100}%)`;
        } else if (o.kind === 'wipe') {
          B.style.opacity = '1';
          B.style.transform = 'none';
          const edge = p * 100;
          B.style.clipPath = o.direction === 'left'
            ? `inset(0 ${100 - edge}% 0 0)`
            : `inset(0 0 0 ${100 - edge}%)`;
        } else if (o.kind === 'iris' || o.kind === 'matchcut') {
          B.style.opacity = '1';
          B.style.transform = 'none';
          const r = p * 150;
          B.style.clipPath = `circle(${r}% at ${o.origin[0] * 100}% ${o.origin[1] * 100}%)`;
        } else if (o.kind === 'whip') {
          // Fast directional slide with motion blur; A exits opposite to B.
          const dir = o.direction === 'right' ? 1 : -1;
          const blur = Math.sin(raw * Math.PI) * 18;
          B.style.opacity = '1';
          B.style.clipPath = 'none';
          B.style.transform = `translateX(${dir * (1 - p) * 100}%)`;
          B.style.filter = `blur(${blur}px)`;
          A.style.transform = `translateX(${-dir * p * 100}%)`;
          A.style.filter = `blur(${blur}px)`;
        } else if (o.kind === 'zoom') {
          B.style.opacity = String(p);
          B.style.clipPath = 'none';
          B.style.transform = `scale(${0.85 + 0.15 * p})`;
          A.style.transform = `scale(${1 + 0.25 * p})`;
          A.style.opacity = String(1 - p);
        } else if (o.kind === 'light' && overlay) {
          B.style.opacity = String(p);
          B.style.clipPath = 'none';
          B.style.transform = 'none';
          overlay.style.opacity = String(Math.sin(raw * Math.PI));
        } else if (o.kind === 'morph' && overlay) {
          const grow = core.ease.inOutCubic(core.seg(raw, 0, 0.55));
          const reveal = core.ease.inOutCubic(core.seg(raw, 0.45, 1));
          overlay.style.transform = `scale(${0.05 + grow * 1.6})`;
          overlay.style.borderRadius = `${50 - grow * 50}%`;
          overlay.style.opacity = String(1 - reveal);
          B.style.opacity = String(reveal);
          B.style.clipPath = 'none';
          B.style.transform = 'none';
        }
      },
      A, B, overlay,
    };
  };
})(window);
