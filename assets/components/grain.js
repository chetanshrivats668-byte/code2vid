/* code2vid component: grain — animated film grain / noise overlay (kills gradient banding).
 *
 *   <canvas id="grain" width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none"></canvas>
 *   const g = C2V.grain({ canvas: '#grain', amount: 0.035, seed: 3, tile: 256 });
 *   window.__seek = (ms) => g.draw(ms / 1000);
 *
 * amount 0.02-0.04 is the sweet spot; above 0.08 it looks dirty. The noise tile is
 * regenerated from a seeded RNG keyed by the frame index, so it is deterministic.
 */
(function (global) {
  'use strict';
  const C2V = (global.C2V = global.C2V || {});
  C2V.grain = function (opts) {
    const core = C2V.core;
    const o = Object.assign({ canvas: null, amount: 0.035, seed: 1, tile: 256, fps: 30, mono: true }, opts || {});
    const cv = typeof o.canvas === 'string' ? document.querySelector(o.canvas) : o.canvas;
    const ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const tile = document.createElement('canvas');
    tile.width = tile.height = o.tile;
    const tctx = tile.getContext('2d');
    let lastFrame = -1;

    function build(frame) {
      const rand = core.rng(o.seed * 7919 + frame * 104729);
      const img = tctx.createImageData(o.tile, o.tile);
      const d = img.data;
      for (let i = 0; i < d.length; i += 4) {
        const v = 128 + (rand() - 0.5) * 255;
        d[i] = d[i + 1] = d[i + 2] = v;
        d[i + 3] = 255;
      }
      tctx.putImageData(img, 0, 0);
    }

    function draw(t) {
      const frame = Math.floor(t * o.fps);
      if (frame !== lastFrame) { build(frame); lastFrame = frame; }
      ctx.clearRect(0, 0, W, H);
      ctx.globalAlpha = o.amount;
      ctx.globalCompositeOperation = 'overlay';
      const pat = ctx.createPattern(tile, 'repeat');
      ctx.fillStyle = pat;
      ctx.fillRect(0, 0, W, H);
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'source-over';
    }
    return { draw, canvas: cv };
  };
})(window);
