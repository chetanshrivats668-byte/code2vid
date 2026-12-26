/* code2vid component: kinetic-type — deterministic text reveal helpers.
 *
 *   C2V.kinetic.split('#headline');                 // wraps words in <span class="kw">
 *   const rev = C2V.kinetic.maskReveal('#headline'); // mask reveal per line
 *   window.__seek = (ms) => rev(ms / 1000, 0.6, 0.8, 0.1);  // t, start, dur, stagger
 *
 * Patterns: maskReveal (clip + translateY), charStagger (per-character rise),
 *           trackingIn (letter-spacing settles), typewriter (deterministic by time).
 * One pattern per piece; keep type still once it lands.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function el(target) {
    return typeof target === 'string' ? document.querySelector(target) : target;
  }

  function split(target, mode) {
    const node = el(target);
    const text = node.textContent;
    node.textContent = '';
    const units = mode === 'chars' ? Array.from(text) : text.split(/(\s+)/);
    const spans = [];
    for (const u of units) {
      if (/^\s+$/.test(u)) { node.appendChild(document.createTextNode(u)); continue; }
      const s = document.createElement('span');
      s.textContent = u;
      s.style.display = 'inline-block';
      s.style.willChange = 'transform, opacity';
      node.appendChild(s);
      spans.push(s);
    }
    return spans;
  }

  function maskReveal(target, opts) {
    const core = C2V.core;
    const o = Object.assign({ stagger: 0.1, distance: 105, ease: core.ease.outExpo }, opts || {});
    const node = el(target);
    const lines = Array.from(node.children.length ? node.children : [node]);
    lines.forEach((line) => {
      line.style.display = 'block';
      line.style.overflow = 'hidden';
      const inner = document.createElement('span');
      inner.style.display = 'block';
      inner.innerHTML = line.innerHTML;
      line.innerHTML = '';
      line.appendChild(inner);
      line.__inner = inner;
    });
    return function (t, start, dur = 0.8, stagger = o.stagger) {
      lines.forEach((line, i) => {
        const p = core.enter(t, start, dur, i, stagger, o.ease);
        line.__inner.style.transform = `translateY(${(1 - p) * o.distance}%)`;
        line.__inner.style.opacity = String(Math.min(1, p * 1.6));
      });
    };
  }

  function charStagger(target, opts) {
    const core = C2V.core;
    const o = Object.assign({ stagger: 0.03, distance: 40, ease: core.ease.outExpo }, opts || {});
    const spans = split(target, 'chars');
    return function (t, start, dur = 0.6, stagger = o.stagger) {
      spans.forEach((s, i) => {
        const p = core.enter(t, start, dur, i, stagger, o.ease);
        s.style.transform = `translateY(${(1 - p) * o.distance}px)`;
        s.style.opacity = String(p);
      });
    };
  }

  function trackingIn(target, opts) {
    const core = C2V.core;
    const o = Object.assign({ from: 0.35, to: -0.02, ease: core.ease.outExpo }, opts || {});
    const node = el(target);
    return function (t, start, dur = 1.0) {
      const p = core.ease.outExpo(core.seg(t, start, start + dur));
      node.style.letterSpacing = `${core.lerp(o.from, o.to, p)}em`;
      node.style.opacity = String(Math.min(1, p * 1.4));
    };
  }

  function typewriter(target, text) {
    const node = el(target);
    return function (t, start, cps = 28) {
      const n = Math.max(0, Math.min(text.length, Math.floor((t - start) * cps)));
      node.textContent = text.slice(0, n);
    };
  }

  C2V.kinetic = { split, maskReveal, charStagger, trackingIn, typewriter };
})(window);
