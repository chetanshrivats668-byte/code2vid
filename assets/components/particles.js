/* code2vid component: particles — seeded 2D particle field on a canvas.
 *
 *   <canvas id="fx" width="1080" height="1920"></canvas>
 *   const field = C2V.particles({ canvas: '#fx', count: 140, seed: 7, color: '#d6ff3f' });
 *   window.__seek = (ms) => field.draw(ms / 1000);
 *
 * Options: count, seed, color, accent, size:[min,max], speed:[min,max], drift,
 *          depth (parallax layers), opacity:[min,max], connect (0..1), connectDist,
 *          glow (px), direction (radians), spread (radians), wrap (bool).
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.particles = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, count: 120, seed: 1, color: '#ffffff', accent: null,
      size: [1.5, 5], speed: [6, 26], drift: 0.6, depth: 3, opacity: [0.15, 0.85],
      connect: 0, connectDist: 120, glow: 0, direction: -Math.PI / 2, spread: Math.PI * 2,
      wrap: true,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const rand = core.rng(o.seed);
    const parts = [];
    for (let i = 0; i < o.count; i++) {
      const layer = Math.floor(rand() * o.depth);
      const ds = (layer + 1) / o.depth;
      parts.push({
        x: rand() * W, y: rand() * H,
        r: core.lerp(o.size[0], o.size[1], rand()) * ds,
        v: core.lerp(o.speed[0], o.speed[1], rand()) * ds,
        a: core.lerp(o.opacity[0], o.opacity[1], rand()),
        ang: o.direction + (rand() - 0.5) * o.spread,
        phase: rand() * Math.PI * 2,
        wob: 0.4 + rand() * 1.2,
        color: (o.accent && rand() > 0.82) ? o.accent : o.color,
      });
    }
    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      const pts = [];
      for (const p of parts) {
        const dx = Math.cos(p.ang) * p.v * t + Math.sin(t * p.wob + p.phase) * o.drift * 12;
        const dy = Math.sin(p.ang) * p.v * t + Math.cos(t * p.wob * 0.7 + p.phase) * o.drift * 8;
        let x = p.x + dx, y = p.y + dy;
        if (o.wrap) { x = ((x % W) + W) % W; y = ((y % H) + H) % H; }
        pts.push({ x, y, r: p.r, a: p.a, color: p.color });
      }
      if (o.connect > 0) {
        ctx.lineWidth = 1;
        for (let i = 0; i < pts.length; i++) {
          for (let j = i + 1; j < pts.length; j++) {
            const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y);
            if (d < o.connectDist) {
              ctx.globalAlpha = (1 - d / o.connectDist) * o.connect;
              ctx.strokeStyle = o.color;
              ctx.beginPath();
              ctx.moveTo(pts[i].x, pts[i].y);
              ctx.lineTo(pts[j].x, pts[j].y);
              ctx.stroke();
            }
          }
        }
      }
      for (const p of pts) {
        ctx.globalAlpha = p.a;
        ctx.fillStyle = p.color;
        ctx.shadowBlur = o.glow;
        ctx.shadowColor = o.glow ? p.color : 'transparent';
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      ctx.shadowBlur = 0;
    }
    return { draw, parts, canvas: cv };
  };
})(window);
