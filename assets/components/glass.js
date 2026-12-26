/* code2vid component: glass — glassmorphism surface (frosted card, pill, panel).
 *
 *   C2V.glass('#card', { radius: 28, blur: 22, tint: 'rgba(255,255,255,0.08)' });
 *
 * Works best over a gradient/photo-like backdrop. Keep it to 1-2 glass surfaces per
 * frame; a whole UI of glass cards reads as a template. Always add a 1px inner
 * highlight and a soft outer shadow so the edge is visible on dark fields.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.glass = function (target, opts) {
    const o = Object.assign({
      radius: 24, blur: 20, tint: 'rgba(255,255,255,0.07)',
      border: 'rgba(255,255,255,0.16)', shadow: '0 24px 60px rgba(0,0,0,0.45)',
      saturate: 1.4, highlight: 0.22,
    }, opts || {});
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    el.style.borderRadius = `${o.radius}px`;
    el.style.background = o.tint;
    el.style.backdropFilter = `blur(${o.blur}px) saturate(${o.saturate})`;
    el.style.webkitBackdropFilter = `blur(${o.blur}px) saturate(${o.saturate})`;
    el.style.border = `1px solid ${o.border}`;
    el.style.boxShadow = `inset 0 1px 0 rgba(255,255,255,${o.highlight}), ${o.shadow}`;
    return el;
  };
})(window);
