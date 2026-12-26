/* code2vid component: product — product showcase helpers (device frame, reflection, callouts).
 *
 *   C2V.product.device('#phone', { kind: 'phone', radius: 64, bezel: 14, color: '#0b0e14' });
 *   C2V.product.reflection('#phone', { opacity: 0.22, gap: 18 });
 *   const c = C2V.product.callout('#phone', '#spec1', { side: 'right' });
 *   window.__seek = (ms) => c.set(C2V.core.ease.outExpo(C2V.core.seg(ms / 1000, 1.2, 1.8)));
 *
 * kinds: 'phone' | 'tablet' | 'laptop' | 'card' | 'bottle' | 'box'.
 * Draw the product with CSS/SVG inside the frame; this only adds the hardware shell.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  const SHAPES = {
    phone: { radius: 58, bezel: 12, aspect: 0.46 },
    tablet: { radius: 34, bezel: 16, aspect: 0.72 },
    laptop: { radius: 18, bezel: 14, aspect: 1.6 },
    card: { radius: 28, bezel: 0, aspect: 1.6 },
    bottle: { radius: 40, bezel: 0, aspect: 0.34 },
    box: { radius: 16, bezel: 0, aspect: 1.0 },
  };

  function device(target, opts) {
    const o = Object.assign({ kind: 'phone', color: '#0b0e14', edge: 'rgba(255,255,255,0.14)' }, opts || {});
    const shape = SHAPES[o.kind] || SHAPES.phone;
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const radius = o.radius === undefined ? shape.radius : o.radius;
    const bezel = o.bezel === undefined ? shape.bezel : o.bezel;
    el.style.borderRadius = `${radius}px`;
    el.style.padding = `${bezel}px`;
    el.style.background = o.color;
    el.style.boxShadow =
      `inset 0 0 0 1px ${o.edge}, inset 0 2px 0 rgba(255,255,255,0.10), ` +
      '0 40px 90px rgba(0,0,0,0.55), 0 8px 24px rgba(0,0,0,0.45)';
    el.style.overflow = 'hidden';
    return el;
  }

  function reflection(target, opts) {
    const o = Object.assign({ opacity: 0.22, gap: 18, height: 0.42 }, opts || {});
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const r = el.cloneNode(true);
    r.removeAttribute('id');
    r.style.position = 'absolute';
    r.style.left = '0';
    r.style.right = '0';
    r.style.top = `calc(100% + ${o.gap}px)`;
    r.style.transform = 'scaleY(-1)';
    r.style.transformOrigin = 'top';
    r.style.opacity = String(o.opacity);
    r.style.filter = 'blur(2px)';
    r.style.maskImage = `linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,0) ${o.height * 100}%)`;
    r.style.webkitMaskImage = `linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,0) ${o.height * 100}%)`;
    r.style.pointerEvents = 'none';
    el.parentElement.appendChild(r);
    return r;
  }

  function callout(target, label, opts) {
    const o = Object.assign({ side: 'right', length: 120, color: '#aab3c2', dot: '#d6ff3f' }, opts || {});
    const el = typeof target === 'string' ? document.querySelector(target) : target;
    const l = typeof label === 'string' ? document.querySelector(label) : label;
    const wrap = document.createElement('div');
    wrap.style.cssText = 'position:absolute;top:50%;height:1px;display:flex;align-items:center;';
    wrap.style[o.side] = '100%';
    wrap.style.background = o.color;
    wrap.style.width = '0px';
    const dot = document.createElement('div');
    dot.style.cssText = `width:10px;height:10px;border-radius:50%;background:${o.dot};flex:0 0 auto;margin-left:-5px;`;
    wrap.appendChild(dot);
    el.appendChild(wrap);
    return {
      set(p) {
        const k = Math.max(0, Math.min(1, p));
        wrap.style.width = `${o.length * k}px`;
        l.style.opacity = String(k);
        l.style.transform = `translateX(${(1 - k) * (o.side === 'right' ? -16 : 16)}px)`;
      },
    };
  }

  C2V.product = { device, reflection, callout, SHAPES };
})(window);
