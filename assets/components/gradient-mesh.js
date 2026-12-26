/* code2vid component: gradient-mesh — smooth multi-colour mesh gradient with slow drift.
 *
 *   const mesh = C2V.gradientMesh({ canvas: '#bg', colors: ['#0b0e14', '#12324a', '#d6ff3f', '#7a2ff7'], seed: 2 });
 *   window.__seek = (ms) => mesh.draw(ms / 1000);
 *
 * Renders at low resolution and upscales with smoothing: fast, banding-free, and the
 * blur hides the interpolation. Add grain.js on top for a premium finish.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.gradientMesh = function (opts) {
    const core = C2V.core;
    const o = Object.assign({
      canvas: null, colors: ['#0b0e14', '#12324a', '#d6ff3f', '#7a2ff7'],
      seed: 1, speed: 0.25, scale: 0.08, contrast: 1.0,
    }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const sw = Math.max(24, Math.round(W * o.scale));
    const sh = Math.max(24, Math.round(H * o.scale));
    const small = document.createElement('canvas');
    small.width = sw; small.height = sh;
    const sctx = small.getContext('2d');
    const img = sctx.createImageData(sw, sh);
    const rand = core.rng(o.seed);

    const pts = o.colors.map((c, i) => ({
      c: hexToRgb(c),
      x: rand(), y: rand(),
      ax: 0.12 + rand() * 0.2, ay: 0.12 + rand() * 0.2,
      px: rand() * Math.PI * 2, py: rand() * Math.PI * 2,
      sp: 0.4 + rand() * 0.6,
    }));

    function hexToRgb(hex) {
      const h = hex.replace('#', '');
      const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
      return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
    }

    function draw(t) {
      const tt = t * o.speed;
      const pos = pts.map((p) => ({
        x: p.x + Math.sin(tt * p.sp + p.px) * p.ax,
        y: p.y + Math.cos(tt * p.sp * 0.8 + p.py) * p.ay,
        c: p.c,
      }));
      const d = img.data;
      let k = 0;
      for (let y = 0; y < sh; y++) {
        const ny = y / (sh - 1);
        for (let x = 0; x < sw; x++) {
          const nx = x / (sw - 1);
          let r = 0, g = 0, b = 0, wsum = 0;
          for (const p of pos) {
            const dx = nx - p.x, dy = ny - p.y;
            const w = 1 / (Math.pow(dx * dx + dy * dy, 1.6) + 0.0008);
            r += p.c[0] * w; g += p.c[1] * w; b += p.c[2] * w; wsum += w;
          }
          d[k++] = Math.min(255, (r / wsum) * o.contrast);
          d[k++] = Math.min(255, (g / wsum) * o.contrast);
          d[k++] = Math.min(255, (b / wsum) * o.contrast);
          d[k++] = 255;
        }
      }
      sctx.putImageData(img, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'high';
      ctx.clearRect(0, 0, W, H);
      ctx.drawImage(small, 0, 0, W, H);
    }
    return { draw, canvas: cv };
  };
})(window);
