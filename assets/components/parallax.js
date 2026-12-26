/* code2vid component: parallax — depth-scaled movement for layered scenes.
 *
 *   const px = C2V.parallax([
 *     { el: '#bg',   depth: 0.3 },
 *     { el: '#mid',  depth: 0.7 },
 *     { el: '#hero', depth: 1.0 },
 *   ]);
 *   window.__seek = (ms) => px.apply(ms / 1000, DURATION, { x: 40, y: 0 });
 *
 * depth 0.3 = far background, 1.0 = foreground. Even 10-30 px of differential sells
 * depth. Combine with camera.js on the stage for a push-in.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.parallax = function (layers) {
    const core = C2V.core;
    const items = layers.map((l) => ({
      node: typeof l.el === 'string' ? document.querySelector(l.el) : l.el,
      depth: l.depth === undefined ? 1 : l.depth,
      scale: l.scale || 0,
    }));
    return {
      apply(t, duration, travel) {
        const tr = Object.assign({ x: 0, y: 0 }, travel || {});
        const p = core.ease.inOutSine(core.seg(t, 0, duration));
        for (const it of items) {
          const dx = tr.x * it.depth * p;
          const dy = tr.y * it.depth * p;
          const s = 1 + it.scale * it.depth * p;
          it.node.style.transform = `translate3d(${dx}px, ${dy}px, 0) scale(${s})`;
        }
      },
      items,
    };
  };
})(window);
