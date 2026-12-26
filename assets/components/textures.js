/* code2vid component: textures — procedural textures (halftone, contour, blueprint, paper).
 *
 *   const tex = C2V.texture({ canvas: '#tex', kind: 'halftone', color: '#d6ff3f', seed: 2 });
 *   window.__seek = (ms) => tex.draw(ms / 1000);
 *
 * kinds: 'halftone' (dot grid with a moving density wave), 'contour' (topographic lines),
 *        'blueprint' (fine grid + crosses), 'paper' (fibre noise), 'dots' (static dot grid).
 * Pick ONE texture language per piece; do not stack four.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.texture = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, kind: 'halftone', color: '#d6ff3f', bg: 'transparent',
      seed: 1, cell: 22, alpha: 0.5, speed: 0.5, lineWidth: 1.5,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const rand = core.rng(o.seed);

    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      if (o.bg !== 'transparent') { ctx.fillStyle = o.bg; ctx.fillRect(0, 0, W, H); }
      ctx.fillStyle = o.color;
      ctx.strokeStyle = o.color;
      ctx.lineWidth = o.lineWidth;

      if (o.kind === 'halftone' || o.kind === 'dots') {
        for (let y = o.cell / 2; y < H; y += o.cell) {
          for (let x = o.cell / 2; x < W; x += o.cell) {
            const wave = o.kind === 'dots' ? 0.5
              : 0.5 + 0.5 * Math.sin((x / W) * 6 + (y / H) * 4 + t * o.speed * 2);
            const r = (o.cell * 0.42) * wave;
            if (r < 0.4) continue;
            ctx.globalAlpha = o.alpha * (0.35 + 0.65 * wave);
            ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
          }
        }
        ctx.globalAlpha = 1;
      } else if (o.kind === 'contour') {
        const rows = 26;
        for (let i = 0; i < rows; i++) {
          ctx.globalAlpha = o.alpha * (0.35 + 0.65 * (i / rows));
          ctx.beginPath();
          for (let x = 0; x <= W; x += 12) {
            const y = (i / rows) * H
              + Math.sin(x * 0.006 + i * 0.5 + t * o.speed) * 26
              + Math.sin(x * 0.013 + i * 0.9) * 12;
            if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      } else if (o.kind === 'blueprint') {
        ctx.globalAlpha = o.alpha * 0.5;
        for (let x = 0; x <= W; x += o.cell) {
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
        }
        for (let y = 0; y <= H; y += o.cell) {
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
        }
        ctx.globalAlpha = o.alpha;
        for (let x = 0; x <= W; x += o.cell * 4) {
          for (let y = 0; y <= H; y += o.cell * 4) {
            ctx.beginPath();
            ctx.moveTo(x - 6, y); ctx.lineTo(x + 6, y);
            ctx.moveTo(x, y - 6); ctx.lineTo(x, y + 6);
            ctx.stroke();
          }
        }
        ctx.globalAlpha = 1;
      } else if (o.kind === 'paper') {
        for (let i = 0; i < 2600; i++) {
          const x = rand() * W, y = rand() * H;
          const len = 4 + rand() * 26;
          const a = rand() * Math.PI;
          ctx.globalAlpha = o.alpha * (0.05 + rand() * 0.18);
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }
    }
    return { draw, canvas: cv };
  };
})(window);
