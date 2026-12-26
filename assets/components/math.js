/* code2vid component: math — function plots, epicycles, 3D projection.
 *
 *   const plot = C2V.math.plot({ canvas: '#plot', fn: (x) => Math.sin(x), domain: [-6, 6], range: [-1.5, 1.5] });
 *   window.__seek = (ms) => plot.draw(C2V.core.ease.outCubic(C2V.core.seg(ms / 1000, 0.3, 1.6)));
 *
 *   const epi = C2V.math.epicycles({ canvas: '#epi', terms: [[3, 1], [1, 3], [2, -2]] });
 *   const proj = C2V.math.project3d({ width: 1080, height: 1080, fov: 700 });
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function plot(opts) {
    const o = Object.assign({
      canvas: null, fn: (x) => Math.sin(x), domain: [-6, 6], range: [-1.5, 1.5],
      color: '#d6ff3f', axis: '#2a3345', width: 5, samples: 400, pad: 60, grid: 0,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const X = (x) => o.pad + ((x - o.domain[0]) / (o.domain[1] - o.domain[0])) * (W - o.pad * 2);
    const Y = (y) => H - o.pad - ((y - o.range[0]) / (o.range[1] - o.range[0])) * (H - o.pad * 2);

    return {
      draw(p) {
        const k = Math.max(0, Math.min(1, p));
        ctx.clearRect(0, 0, W, H);
        if (o.grid) {
          ctx.strokeStyle = o.axis;
          ctx.globalAlpha = 0.35;
          ctx.lineWidth = 1;
          for (let i = 0; i <= o.grid; i++) {
            const gx = o.pad + (i / o.grid) * (W - o.pad * 2);
            ctx.beginPath(); ctx.moveTo(gx, o.pad); ctx.lineTo(gx, H - o.pad); ctx.stroke();
            const gy = o.pad + (i / o.grid) * (H - o.pad * 2);
            ctx.beginPath(); ctx.moveTo(o.pad, gy); ctx.lineTo(W - o.pad, gy); ctx.stroke();
          }
          ctx.globalAlpha = 1;
        }
        ctx.strokeStyle = o.axis;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(o.pad, Y(0)); ctx.lineTo(W - o.pad, Y(0)); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(X(0), o.pad); ctx.lineTo(X(0), H - o.pad); ctx.stroke();

        ctx.strokeStyle = o.color;
        ctx.lineWidth = o.width;
        ctx.lineJoin = 'round';
        ctx.lineCap = 'round';
        ctx.beginPath();
        const n = Math.max(2, Math.round(o.samples * k));
        for (let i = 0; i <= n; i++) {
          const x = o.domain[0] + (i / o.samples) * (o.domain[1] - o.domain[0]);
          const y = o.fn(x);
          if (!isFinite(y)) continue;
          const px = X(x), py = Y(y);
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.stroke();
      },
      canvas: cv,
    };
  }

  function epicycles(opts) {
    const o = Object.assign({ canvas: null, terms: [[3, 1], [1, 3], [2, -2]], color: '#d6ff3f', trail: 220, scale: 60 }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const cx = cv.width / 2, cy = cv.height / 2;
    function point(t) {
      let x = 0, y = 0;
      for (const [f, a] of o.terms) {
        x += Math.cos(t * f) * o.scale * a;
        y += Math.sin(t * f) * o.scale * a;
      }
      return [cx + x, cy + y];
    }
    return {
      draw(t) {
        ctx.clearRect(0, 0, cv.width, cv.height);
        ctx.strokeStyle = o.color;
        ctx.lineWidth = 3;
        ctx.beginPath();
        for (let i = 0; i <= o.trail; i++) {
          const [x, y] = point(t - (i / o.trail) * 2);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.globalAlpha = 0.85;
        ctx.stroke();
        ctx.globalAlpha = 1;
        const [hx, hy] = point(t);
        ctx.fillStyle = o.color;
        ctx.beginPath(); ctx.arc(hx, hy, 8, 0, Math.PI * 2); ctx.fill();
      },
      point,
      canvas: cv,
    };
  }

  function project3d(opts) {
    const o = Object.assign({ width: 1080, height: 1080, fov: 700, distance: 4 }, opts || {});
    return function (x, y, z, rotY, rotX) {
      const cy = Math.cos(rotY || 0), sy = Math.sin(rotY || 0);
      const cx = Math.cos(rotX || 0), sx = Math.sin(rotX || 0);
      let X = x * cy - z * sy;
      let Z = x * sy + z * cy;
      let Y = y * cx - Z * sx;
      Z = y * sx + Z * cx;
      const d = o.distance + Z;
      const k = o.fov / Math.max(0.1, d);
      return { x: o.width / 2 + X * k, y: o.height / 2 + Y * k, z: d, scale: k / o.fov };
    };
  }

  C2V.math = { plot, epicycles, project3d };
})(window);
