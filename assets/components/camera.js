/* code2vid component: camera — virtual camera rig for a stage element.
 *
 *   const cam = C2V.camera('#stage', { move: 'dolly', amount: 0.06 });
 *   window.__seek = (ms) => cam.apply(ms / 1000, DURATION);
 *
 * Moves (2D approximations of real camera moves):
 *   'push'/'dolly'  scale 1 -> 1+amount (slow push-in; 0.04-0.08 reads cinematic)
 *   'truck'         horizontal slide, amount px (left/right)
 *   'pedestal'      vertical slide, amount px (up/down)
 *   'pan'           horizontal slide + slight rotation, amount px
 *   'tilt'          vertical slide + slight rotation, amount px
 *   'orbit'         rotate amount degrees around origin
 *   'crane'         vertical rise + scale, amount px
 *   'follow'        diagonal drift, amount px
 *   'rackFocus'     blur from -> to at a time fraction (see rackFocus option)
 * Explicit keyframes: from: {x,y,scale,rotate,blur} to: {...} override `move`.
 * Parallax: parallax: [{ el: '#bg', depth: 0.2 }, ...] moves layers at depth * pan.
 * Focal length: focal: { from: 35, to: 85 } (mm) -> relative zoom = to/from.
 * Legacy options still work: push, pan:[dx,dy], orbit, shake, focus.
 *
 * Keep it slow and motivated: 1.05-1.06 push or 2-4% pan. Fast zooms read as
 * amateur unless the story motivates them. One move per shot.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.camera = function (target, opts) {
    const core = C2V.core;
    const o = Object.assign({
      move: null, amount: null,
      push: 0.05, pan: [0, 0], orbit: 0, shake: 0, focus: 0,
      origin: '50% 50%', ease: core.ease.inOutSine, start: 0, end: null,
      from: null, to: null, rackFocus: null, parallax: null, focal: null,
    }, opts || {});
    const node = typeof target === 'string' ? document.querySelector(target) : target;
    node.style.transformOrigin = o.origin;
    const layers = (o.parallax || []).map((layer) => ({
      node: typeof layer.el === 'string' ? document.querySelector(layer.el) : layer.el,
      depth: layer.depth == null ? 0.3 : layer.depth,
    })).filter((layer) => layer.node);

    function baseMove(p) {
      const amt = o.amount == null ? null : o.amount;
      switch (o.move) {
        case 'dolly': case 'push':
          return { x: 0, y: 0, scale: 1 + (amt == null ? o.push : amt) * p, rotate: 0 };
        case 'truck':
          return { x: (amt == null ? 40 : amt) * p, y: 0, scale: 1, rotate: 0 };
        case 'pedestal':
          return { x: 0, y: (amt == null ? 30 : amt) * p, scale: 1, rotate: 0 };
        case 'pan':
          return { x: (amt == null ? 40 : amt) * p, y: 0, scale: 1, rotate: (amt == null ? 40 : amt) * 0.02 * p };
        case 'tilt':
          return { x: 0, y: (amt == null ? 30 : amt) * p, scale: 1, rotate: (amt == null ? 30 : amt) * 0.02 * p };
        case 'orbit':
          return { x: 0, y: 0, scale: 1, rotate: (amt == null ? 6 : amt) * p };
        case 'crane':
          return { x: 0, y: -(amt == null ? 60 : amt) * p, scale: 1 + 0.03 * p, rotate: 0 };
        case 'follow':
          return { x: (amt == null ? 30 : amt) * p, y: (amt == null ? 18 : amt) * 0.6 * p, scale: 1, rotate: 0 };
        default:
          return { x: o.pan[0] * p, y: o.pan[1] * p, scale: 1 + o.push * p, rotate: o.orbit * p };
      }
    }

    return {
      apply(t, duration) {
        const end = o.end === null ? duration : o.end;
        const p = o.ease(core.seg(t, o.start, end));
        let state;
        if (o.from || o.to) {
          const f = Object.assign({ x: 0, y: 0, scale: 1, rotate: 0, blur: 0 }, o.from || {});
          const g = Object.assign({ x: 0, y: 0, scale: 1, rotate: 0, blur: 0 }, o.to || {});
          state = {
            x: core.lerp(f.x, g.x, p), y: core.lerp(f.y, g.y, p),
            scale: core.lerp(f.scale, g.scale, p), rotate: core.lerp(f.rotate, g.rotate, p),
            blur: core.lerp(f.blur, g.blur, p),
          };
        } else {
          state = baseMove(p);
          state.blur = o.focus * p;
        }
        if (o.focal && o.focal.from && o.focal.to) {
          state.scale *= core.lerp(1, o.focal.to / o.focal.from, p);
        }
        if (o.rackFocus) {
          const rf = Object.assign({ from: 0, to: 8, at: 0.5, dur: 0.4 }, o.rackFocus);
          const at = rf.at * duration;
          const q = core.ease.inOutCubic(core.seg(t, at, at + rf.dur));
          state.blur = core.lerp(rf.from, rf.to, q);
        }
        const sh = o.shake;
        const sx = sh ? Math.sin(t * 37.1) * sh * 0.6 + Math.sin(t * 11.3) * sh * 0.4 : 0;
        const sy = sh ? Math.cos(t * 29.7) * sh * 0.6 + Math.cos(t * 13.9) * sh * 0.4 : 0;
        node.style.transform =
          `translate(${state.x + sx}px, ${state.y + sy}px) scale(${state.scale}) rotate(${state.rotate}deg)`;
        if (state.blur) node.style.filter = `blur(${state.blur}px)`;
        for (const layer of layers) {
          layer.node.style.transform =
            `translate(${state.x * layer.depth}px, ${state.y * layer.depth}px)`;
        }
      },
      node,
    };
  };
  // Relative zoom for a focal-length change (mm): 35 -> 85 gives ~2.43x.
  C2V.camera.fovScale = (focalFrom, focalTo) => focalTo / focalFrom;
})(window);
