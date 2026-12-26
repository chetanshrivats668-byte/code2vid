/* code2vid component: charts — animated bar / line / donut charts on canvas.
 *
 *   const chart = C2V.chart({ canvas: '#chart', kind: 'bar', data: [12, 28, 19, 34, 41],
 *                             labels: ['Q1','Q2','Q3','Q4','Q5'], color: '#d6ff3f', axis: '#2a3345' });
 *   window.__seek = (ms) => chart.draw(ms / 1000, 0.4, 1.2);   // t, start, dur
 *
 * kinds: 'bar' | 'line' | 'donut'. Always label real data; never invent statistics.
 * Bars grow from the baseline with a stagger; lines draw with a moving head; donuts sweep.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.chart = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, kind: 'bar', data: [10, 20, 30], labels: null,
      color: '#d6ff3f', color2: '#4aa8ff', axis: '#2a3345', text: '#aab3c2',
      font: '600 22px "Segoe UI", Arial, sans-serif', pad: 48, gap: 0.35,
      max: null, valueFormat: (v) => String(v), lineWidth: 5, fill: true,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const max = o.max !== null ? o.max : Math.max.apply(null, o.data) * 1.15;

    function draw(t, start = 0, dur = 1.0) {
      ctx.clearRect(0, 0, W, H);
      const p = core.ease.outExpo(core.seg(t, start, start + dur));
      const x0 = o.pad, y0 = H - o.pad, x1 = W - o.pad, y1 = o.pad;
      const cw = x1 - x0, ch = y0 - y1;

      if (o.kind === 'bar') {
        const n = o.data.length;
        const slot = cw / n;
        const bw = slot * (1 - o.gap);
        ctx.strokeStyle = o.axis;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y0); ctx.stroke();
        o.data.forEach((v, i) => {
          const pi = core.ease.outExpo(core.seg(t, start + i * 0.08, start + i * 0.08 + dur));
          const h = (v / max) * ch * pi;
          const x = x0 + i * slot + (slot - bw) / 2;
          const g = ctx.createLinearGradient(0, y0 - h, 0, y0);
          g.addColorStop(0, o.color);
          g.addColorStop(1, o.color2);
          ctx.fillStyle = g;
          ctx.beginPath();
          const r = Math.min(10, bw / 2);
          ctx.moveTo(x, y0);
          ctx.lineTo(x, y0 - h + r);
          ctx.quadraticCurveTo(x, y0 - h, x + r, y0 - h);
          ctx.lineTo(x + bw - r, y0 - h);
          ctx.quadraticCurveTo(x + bw, y0 - h, x + bw, y0 - h + r);
          ctx.lineTo(x + bw, y0);
          ctx.closePath();
          ctx.fill();
          if (o.labels) {
            ctx.fillStyle = o.text;
            ctx.font = o.font;
            ctx.textAlign = 'center';
            ctx.fillText(o.labels[i], x + bw / 2, y0 + 34);
          }
          ctx.fillStyle = o.color;
          ctx.textAlign = 'center';
          ctx.fillText(o.valueFormat(v), x + bw / 2, y0 - h - 14);
        });
      } else if (o.kind === 'line') {
        const n = o.data.length;
        const pts = o.data.map((v, i) => ({
          x: x0 + (i / Math.max(1, n - 1)) * cw,
          y: y0 - (v / max) * ch,
        }));
        const head = p * (n - 1);
        ctx.strokeStyle = o.axis;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y0); ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        for (let i = 1; i < n; i++) {
          if (i > head) break;
          const prev = pts[i - 1], cur = pts[i];
          const f = Math.min(1, head - (i - 1));
          const mx = core.lerp(prev.x, cur.x, f);
          const my = core.lerp(prev.y, cur.y, f);
          ctx.quadraticCurveTo(prev.x, prev.y, (prev.x + mx) / 2, (prev.y + my) / 2);
          ctx.lineTo(mx, my);
        }
        ctx.strokeStyle = o.color;
        ctx.lineWidth = o.lineWidth;
        ctx.lineJoin = 'round';
        ctx.lineCap = 'round';
        ctx.stroke();
        if (o.fill) {
          ctx.lineTo(pts[Math.min(n - 1, Math.floor(head))].x, y0);
          ctx.lineTo(pts[0].x, y0);
          ctx.closePath();
          const g = ctx.createLinearGradient(0, y1, 0, y0);
          g.addColorStop(0, o.color + '55');
          g.addColorStop(1, 'transparent');
          ctx.fillStyle = g;
          ctx.fill();
        }
        const hi = Math.min(n - 1, Math.floor(head));
        ctx.fillStyle = o.color;
        ctx.beginPath(); ctx.arc(pts[hi].x, pts[hi].y, 9, 0, Math.PI * 2); ctx.fill();
      } else if (o.kind === 'donut') {
        const total = o.data.reduce((a, b) => a + b, 0) || 1;
        const cx = W / 2, cy = H / 2;
        const R = Math.min(W, H) * 0.36;
        const r = R * 0.62;
        let a0 = -Math.PI / 2;
        o.data.forEach((v, i) => {
          const sweep = (v / total) * Math.PI * 2 * p;
          ctx.beginPath();
          ctx.arc(cx, cy, R, a0, a0 + sweep);
          ctx.arc(cx, cy, r, a0 + sweep, a0, true);
          ctx.closePath();
          ctx.fillStyle = i % 2 ? o.color2 : o.color;
          ctx.fill();
          a0 += sweep;
        });
        ctx.fillStyle = o.text;
        ctx.font = o.font;
        ctx.textAlign = 'center';
        ctx.fillText(o.valueFormat(Math.round(total * p)), cx, cy + 8);
      }
    }
    return { draw, canvas: cv };
  };
})(window);
