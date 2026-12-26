/* code2vid component: camera — virtual camera for a stage element.
 *
 *   const cam = C2V.camera('#stage', { push: 0.06, pan: [0, -18], shake: 0 });
 *   window.__seek = (ms) => cam.apply(ms / 1000, DURATION);
 *
 * Moves: push (scale 1 -> 1+push), pan ([dx,dy] px over the clip), orbit (rotate deg),
 *        shake (px, deterministic sine noise), focus (blur px on the stage).
 * Keep it slow: 1.05-1.06 push or 2-4% pan. Fast zooms read as amateur unless motivated.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.camera = function (target, opts) {
    const core = C2V.core;
    const o = Object.assign({
      push: 0.05, pan: [0, 0], orbit: 0, shake: 0, focus: 0,
      origin: '50% 50%', ease: core.ease.inOutSine, start: 0, end: null,
    }, opts || {});
    const node = typeof target === 'string' ? document.querySelector(target) : target;
    node.style.transformOrigin = o.origin;
    return {
      apply(t, duration) {
        const end = o.end === null ? duration : o.end;
        const p = o.ease(core.seg(t, o.start, end));
        const s = 1 + o.push * p;
        const dx = o.pan[0] * p;
        const dy = o.pan[1] * p;
        const rot = o.orbit * p;
        const sh = o.shake;
        const sx = sh ? Math.sin(t * 37.1) * sh * 0.6 + Math.sin(t * 11.3) * sh * 0.4 : 0;
        const sy = sh ? Math.cos(t * 29.7) * sh * 0.6 + Math.cos(t * 13.9) * sh * 0.4 : 0;
        node.style.transform =
          `translate(${dx + sx}px, ${dy + sy}px) scale(${s}) rotate(${rot}deg)`;
        if (o.focus) node.style.filter = `blur(${o.focus * p}px)`;
      },
      node,
    };
  };
})(window);
