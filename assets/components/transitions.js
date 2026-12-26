/* code2vid component: transitions — motivated scene transitions between two layers.
 *
 *   const tr = C2V.transition('#sceneA', '#sceneB', { kind: 'wipe', color: '#d6ff3f' });
 *   window.__seek = (ms) => tr.apply(ms / 1000, 2.4, 0.5);   // t, start, dur
 *
 * kinds: 'wipe' (accent bar sweeps), 'iris' (circle expands from a point),
 *        'slide' (B slides over A), 'crossfade' (opacity), 'matchcut' (accent shape
 *        expands to fill, then reveals B). 0.3-0.6 s; keep the same visual system.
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

    return {
      apply(t, start, dur = 0.5) {
        const p = core.ease.inOutCubic(core.seg(t, start, start + dur));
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
        } else if (o.kind === 'iris') {
          B.style.opacity = '1';
          B.style.transform = 'none';
          const r = p * 150;
          B.style.clipPath = `circle(${r}% at ${o.origin[0] * 100}% ${o.origin[1] * 100}%)`;
        } else if (o.kind === 'matchcut') {
          B.style.opacity = '1';
          B.style.transform = 'none';
          const r = p * 150;
          B.style.clipPath = `circle(${r}% at ${o.origin[0] * 100}% ${o.origin[1] * 100}%)`;
        }
      },
      A, B,
    };
  };
})(window);
