/* code2vid component: diagrams — animated flow, network and timeline diagrams on canvas.
 *
 *   const d = C2V.diagram({ canvas: '#diagram', kind: 'flow',
 *     nodes: [{ id: 'a', label: 'Brief', x: 0.15, y: 0.5 }, { id: 'b', label: 'Code', x: 0.5, y: 0.5 }],
 *     edges: [['a', 'b']] });
 *   window.__seek = (ms) => d.draw(ms / 1000, 0.3, 1.4);
 *
 * kinds: 'flow' (nodes + animated connectors), 'network' (force-free radial graph),
 *        'timeline' (horizontal milestones). Node x/y are 0..1 of the canvas.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.diagram = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, kind: 'flow', nodes: [], edges: [], color: '#d6ff3f', line: '#2a3345',
      text: '#f4f1ea', font: '600 26px "Segoe UI", Arial, sans-serif', nodeR: 34, pad: 80,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const pos = {};
    for (const n of o.nodes) pos[n.id] = { x: o.pad + n.x * (W - o.pad * 2), y: o.pad + n.y * (H - o.pad * 2), n };

    function draw(t, start = 0, dur = 1.2) {
      ctx.clearRect(0, 0, W, H);
      const p = core.ease.outExpo(core.seg(t, start, start + dur));

      if (o.kind === 'timeline') {
        const y = H / 2;
        ctx.strokeStyle = o.line;
        ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(o.pad, y); ctx.lineTo(o.pad + (W - o.pad * 2) * p, y); ctx.stroke();
        o.nodes.forEach((n, i) => {
          const x = o.pad + n.x * (W - o.pad * 2);
          const pi = core.ease.outBack(core.seg(t, start + i * 0.12, start + i * 0.12 + 0.5));
          if (pi <= 0) return;
          ctx.fillStyle = o.color;
          ctx.beginPath(); ctx.arc(x, y, o.nodeR * 0.42 * pi, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = o.text;
          ctx.font = o.font;
          ctx.textAlign = 'center';
          ctx.globalAlpha = pi;
          ctx.fillText(n.label, x, y - 46);
          ctx.globalAlpha = 1;
        });
        return;
      }

      for (const [a, b] of o.edges) {
        const A = pos[a], B = pos[b];
        if (!A || !B) continue;
        const pe = core.ease.outCubic(core.seg(t, start + 0.2, start + 0.2 + dur * 0.7));
        const ex = core.lerp(A.x, B.x, pe), ey = core.lerp(A.y, B.y, pe);
        ctx.strokeStyle = o.line;
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(ex, ey); ctx.stroke();
        if (pe > 0.98) {
          const ang = Math.atan2(B.y - A.y, B.x - A.x);
          ctx.fillStyle = o.color;
          ctx.beginPath();
          ctx.moveTo(B.x - Math.cos(ang) * o.nodeR, B.y - Math.sin(ang) * o.nodeR);
          ctx.lineTo(B.x - Math.cos(ang - 0.4) * (o.nodeR + 14), B.y - Math.sin(ang - 0.4) * (o.nodeR + 14));
          ctx.lineTo(B.x - Math.cos(ang + 0.4) * (o.nodeR + 14), B.y - Math.sin(ang + 0.4) * (o.nodeR + 14));
          ctx.closePath(); ctx.fill();
        }
      }
      o.nodes.forEach((n, i) => {
        const P = pos[n.id];
        const pi = core.ease.outBack(core.seg(t, start + i * 0.1, start + i * 0.1 + 0.55));
        if (pi <= 0) return;
        ctx.globalAlpha = Math.min(1, pi);
        ctx.fillStyle = o.color;
        ctx.beginPath(); ctx.arc(P.x, P.y, o.nodeR * pi, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#0b0e14';
        ctx.font = o.font;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(n.label, P.x, P.y + 1);
        ctx.globalAlpha = 1;
      });
    }
    return { draw, canvas: cv, pos };
  };
})(window);
