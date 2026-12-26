/* code2vid component: backgrounds — animated canvas backgrounds.
 *
 *   const bg = C2V.background({ canvas: '#bg', kind: 'aurora', colors: ['#1b2a4a', '#0b0e14', '#d6ff3f'], seed: 4 });
 *   window.__seek = (ms) => bg.draw(ms / 1000);
 *
 * kinds:
 *   'aurora' — slow drifting radial blobs (premium dark fields)
 *   'grid'   — perspective grid receding to a horizon (futuristic / retro)
 *   'stars'  — parallax starfield (space / cinematic)
 *   'rays'   — soft light shafts from a point (cinematic / stage)
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.background = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, kind: 'aurora', colors: ['#1b2a4a', '#0b0e14', '#d6ff3f'],
      seed: 1, speed: 1, blobs: 5, horizon: 0.62, density: 220, alpha: 0.5,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const rand = core.rng(o.seed);

    const blobs = [];
    for (let i = 0; i < o.blobs; i++) {
      blobs.push({
        x: rand() * W, y: rand() * H * 0.8,
        r: (0.25 + rand() * 0.45) * Math.max(W, H),
        c: o.colors[i % o.colors.length],
        ph: rand() * Math.PI * 2,
        sp: 0.15 + rand() * 0.35,
        amp: 0.06 + rand() * 0.1,
      });
    }
    const stars = [];
    for (let i = 0; i < o.density; i++) {
      stars.push({ x: rand() * W, y: rand() * H, z: 0.2 + rand() * 0.8, tw: rand() * Math.PI * 2 });
    }

    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      const tt = t * o.speed;
      if (o.kind === 'aurora') {
        ctx.fillStyle = o.colors[1] || '#0b0e14';
        ctx.fillRect(0, 0, W, H);
        ctx.globalCompositeOperation = 'lighter';
        for (const b of blobs) {
          const x = b.x + Math.sin(tt * b.sp + b.ph) * W * b.amp;
          const y = b.y + Math.cos(tt * b.sp * 0.8 + b.ph) * H * b.amp * 0.6;
          const g = ctx.createRadialGradient(x, y, 0, x, y, b.r);
          g.addColorStop(0, b.c);
          g.addColorStop(1, 'transparent');
          ctx.globalAlpha = o.alpha * 0.35;
          ctx.fillStyle = g;
          ctx.fillRect(0, 0, W, H);
        }
        ctx.globalCompositeOperation = 'source-over';
        ctx.globalAlpha = 1;
      } else if (o.kind === 'grid') {
        ctx.fillStyle = o.colors[1] || '#0b0e14';
        ctx.fillRect(0, 0, W, H);
        const hy = H * o.horizon;
        ctx.strokeStyle = o.colors[0];
        ctx.lineWidth = 1.5;
        const rows = 18;
        for (let i = 0; i < rows; i++) {
          const p = ((i + (tt * 0.6) % 1) / rows);
          const y = hy + Math.pow(p, 2.4) * (H - hy);
          ctx.globalAlpha = 0.15 + p * 0.55;
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
        }
        const cols = 16;
        for (let i = -cols; i <= cols; i++) {
          ctx.globalAlpha = 0.28;
          ctx.beginPath();
          ctx.moveTo(W / 2 + i * (W / cols) * 0.12, hy);
          ctx.lineTo(W / 2 + i * (W / cols) * 1.6, H);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      } else if (o.kind === 'stars') {
        ctx.fillStyle = o.colors[1] || '#05070c';
        ctx.fillRect(0, 0, W, H);
        for (const s of stars) {
          const y = ((s.y + tt * 40 * s.z) % H + H) % H;
          const a = 0.35 + 0.65 * Math.abs(Math.sin(tt * 1.5 + s.tw));
          ctx.globalAlpha = a * s.z;
          ctx.fillStyle = o.colors[0];
          ctx.beginPath();
          ctx.arc(s.x, y, 0.6 + s.z * 1.8, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      } else if (o.kind === 'rays') {
        ctx.fillStyle = o.colors[1] || '#0b0e14';
        ctx.fillRect(0, 0, W, H);
        const cx = W * 0.5, cy = -H * 0.15;
        ctx.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 9; i++) {
          const a = -Math.PI / 2 + (i - 4) * 0.16 + Math.sin(tt * 0.3 + i) * 0.02;
          const spread = 0.035 + (i % 3) * 0.012;
          ctx.globalAlpha = 0.05 + 0.05 * Math.abs(Math.sin(tt * 0.5 + i));
          ctx.fillStyle = o.colors[0];
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.lineTo(cx + Math.cos(a - spread) * H * 2, cy + Math.sin(a - spread) * H * 2);
          ctx.lineTo(cx + Math.cos(a + spread) * H * 2, cy + Math.sin(a + spread) * H * 2);
          ctx.closePath();
          ctx.fill();
        }
        ctx.globalCompositeOperation = 'source-over';
        ctx.globalAlpha = 1;
      }
    }
    return { draw, canvas: cv };
  };
})(window);
