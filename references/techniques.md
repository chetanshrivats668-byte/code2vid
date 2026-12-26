# Techniques

Pick the tool by the job. All of them can be mixed in one scene.

| Need | Use |
|---|---|
| Text and layout | HTML and CSS |
| Icons, illustration, line drawing, morphs | Inline SVG |
| Hundreds or thousands of moving items | Canvas 2D |
| Gradients in motion, fluid, noise, glow | WebGL fragment shader with `uniform float t` |
| 3D objects and camera | CSS 3D transforms, or Three.js saved into the project folder |

## Film grain

Static grain as an SVG overlay (use `data-check="ignore"` on decoration):

```html
<svg data-check="ignore" style="position:absolute;inset:0;width:100%;height:100%;
     opacity:.08;mix-blend-mode:overlay;pointer-events:none">
  <filter id="n"><feTurbulence baseFrequency=".8" numOctaves="3" seed="3"/></filter>
  <rect width="100%" height="100%" filter="url(#n)"/>
</svg>
```

## Vignette and soft shadow

```css
.vignette { position:absolute; inset:0;
  background:radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.45)); }
.card { box-shadow:0 4px 10px rgba(0,0,0,.25), 0 30px 80px rgba(0,0,0,.30); }
```

## Line drawing

```js
const len = path.getTotalLength();
path.style.strokeDasharray = len;
path.style.strokeDashoffset = len * (1 - easeInOut(at(t, 1, 1.5)));
```

## Mask reveal for headlines

Wrap each line in a box with `overflow:hidden`, then slide the line up with
`translateY((1 - p) * 110%)`. Give the box some bottom padding so descenders are not cut.

## Camera

Put the whole scene in one `#world` element and animate its transform:

```js
world.style.transform = `scale(${lerp(1, 1.06, at(t, 0, SCENE.duration))})`;
```

## Scenes and transitions

Give each scene a start and end time, and draw it only inside that window:

```js
const scenes = [[intro, 0, 3], [detail, 2.6, 7], [outro, 6.6, 10]];  // overlap = transition
for (const [el, a, b] of scenes) {
  el.style.display = t >= a && t < b ? '' : 'none';
  el.style.opacity = Math.min(a === 0 ? 1 : at(t, a, .4), b === SCENE.duration ? 1 : 1 - at(t, b - .4, .4));
}
```

A shape that expands to cover the frame and then uncovers the next scene usually looks better
than a crossfade, which overlaps two sets of text.

## Characters

Build a character from grouped SVG parts (body, head, eyes, arms), each with its pivot set by
`transform-origin`. Animate with small sine motions for breathing, a blink every few seconds,
and squash and stretch on jumps. Keep proportions simple and consistent.

## Animated charts

Draw from the real data in an array. Grow bars from the baseline, start the y axis at zero
for bars, count numbers up with the same easing as the bar, and label units and the source.

## WebGL

Set `preserveDrawingBuffer: true` on the context, pass `t` as a uniform, and draw once inside
`renderFrame`. Headless machines render on the CPU, so keep loops in the shader small.
