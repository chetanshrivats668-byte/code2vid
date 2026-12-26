/* code2vid component: morph — shape morphing between two point sets (SVG path or canvas).
 *
 *   const m = C2V.morph({ from: circle(120, 60), to: star(120, 60, 5), canvas: '#shape' });
 *   window.__seek = (ms) => m.draw(C2V.core.ease.inOutCubic(C2V.core.seg(ms / 1000, 0.5, 1.5)));
 *
 * Both point sets must have the same length. Helpers: C2V.morph.circle(r, n),
 * C2V.morph.star(r, n, points), C2V.morph.polygon(points, n) (resampled).
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});

  function circle(r, n) {
    const pts = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 - Math.PI / 2;
      pts.push([Math.cos(a) * r, Math.sin(a) * r]);
    }
    return pts;
  }

  function star(r, n, points) {
    const pts = [];
    const k = points || 5;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 - Math.PI / 2;
      const rr = (i % Math.round(n / (k * 2)) === 0) ? r : r * 0.45;
      pts.push([Math.cos(a) * rr, Math.sin(a) * rr]);
    }
    return pts;
  }

  function polygon(points, n) {
    // Resample a closed polygon to n evenly spaced points along its perimeter.
    const out = [];
    const segs = [];
    let total = 0;
    for (let i = 0; i < points.length; i++) {
      const a = points[i], b = points[(i + 1) % points.length];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      segs.push({ a, b, len });
      total += len;
    }
    for (let i = 0; i < n; i++) {
      let d = (i / n) * total;
      for (const s of segs) {
        if (d <= s.len) {
          const f = s.len ? d / s.len : 0;
          out.push([s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1] + (s.b[1] - s.a[1]) * f]);
          break;
        }
        d -= s.len;
      }
    }
    return out;
  }

  function morph(opts) {
    const o = Object.assign({ from: null, to: null, canvas: null, fill: '#d6ff3f', stroke: null, lineWidth: 3 }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const cx = cv.width / 2, cy = cv.height / 2;
    return {
      draw(p) {
        const k = Math.max(0, Math.min(1, p));
        ctx.clearRect(0, 0, cv.width, cv.height);
        ctx.beginPath();
        for (let i = 0; i < o.from.length; i++) {
          const x = cx + o.from[i][0] + (o.to[i][0] - o.from[i][0]) * k;
          const y = cy + o.from[i][1] + (o.to[i][1] - o.from[i][1]) * k;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.closePath();
        if (o.fill) { ctx.fillStyle = o.fill; ctx.fill(); }
        if (o.stroke) { ctx.strokeStyle = o.stroke; ctx.lineWidth = o.lineWidth; ctx.stroke(); }
      },
      canvas: cv,
    };
  }

  morph.circle = circle;
  morph.star = star;
  morph.polygon = polygon;
  C2V.morph = morph;
})(window);
