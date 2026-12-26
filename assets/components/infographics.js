/* code2vid component: infographics — stat cards, progress rings, callouts.
 *
 *   const ring = C2V.infographics.ring('#ring', { value: 0.72, color: '#d6ff3f', track: '#1b2230' });
 *   window.__seek = (ms) => ring.set(C2V.core.ease.outExpo(C2V.core.seg(ms / 1000, 0.4, 1.4)));
 *
 *   C2V.infographics.count(el, 0, 1280, p, (v) => Math.round(v).toLocaleString('en-US'));
 *   C2V.infographics.callout('#pin', '#label', { side: 'right' });   // connector line + label
 *
 * Numbers must be real or clearly labelled as sample data.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function ring(target, opts) {
    const o = Object.assign({ value: 0, color: '#d6ff3f', track: '#1b2230', width: 14, size: 220 }, opts || {});
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const r = (o.size - o.width) / 2;
    const c = 2 * Math.PI * r;
    el.innerHTML =
      `<svg width="${o.size}" height="${o.size}" viewBox="0 0 ${o.size} ${o.size}">` +
      `<circle cx="${o.size / 2}" cy="${o.size / 2}" r="${r}" fill="none" stroke="${o.track}" stroke-width="${o.width}"/>` +
      `<circle class="c2v-ring-fg" cx="${o.size / 2}" cy="${o.size / 2}" r="${r}" fill="none" stroke="${o.color}" ` +
      `stroke-width="${o.width}" stroke-linecap="round" transform="rotate(-90 ${o.size / 2} ${o.size / 2})" ` +
      `stroke-dasharray="${c}" stroke-dashoffset="${c}"/></svg>`;
    const fg = el.querySelector('.c2v-ring-fg');
    return {
      set(p) {
        const v = Math.max(0, Math.min(1, p)) * o.value;
        fg.setAttribute('stroke-dashoffset', String(c * (1 - v)));
      },
      el,
    };
  }

  function count(target, from, to, p, fmt) {
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const v = from + (to - from) * Math.max(0, Math.min(1, p));
    el.textContent = fmt ? fmt(v) : String(Math.round(v));
    return el;
  }

  function callout(pin, label, opts) {
    const o = Object.assign({ side: 'right', length: 90, color: '#aab3c2' }, opts || {});
    const p = typeof pin === 'string' ? document.querySelector(pin) : pin;
    const l = typeof label === 'string' ? document.querySelector(label) : label;
    const line = document.createElement('div');
    line.style.cssText = `position:absolute;height:1px;background:${o.color};transform-origin:left center;`;
    p.appendChild(line);
    return {
      set(progress) {
        const k = Math.max(0, Math.min(1, progress));
        line.style.width = `${o.length * k}px`;
        line.style.left = o.side === 'right' ? '100%' : 'auto';
        line.style.right = o.side === 'left' ? '100%' : 'auto';
        line.style.top = '50%';
        l.style.opacity = String(k);
      },
    };
  }

  C2V.infographics = { ring, count, callout };
})(window);
