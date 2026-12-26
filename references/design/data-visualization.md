# Data Visualization

## Rules that matter

- **Never invent data.** Use the user's numbers, or clearly label sample data
  ("Sample data — illustrative only").
- **One message per chart.** The title states the insight, not the metric name.
- **Start the y-axis at zero** for bars. Truncated axes mislead.
- **Label directly** where possible instead of a legend.
- **Colour carries meaning:** one accent for the highlighted series, muted grey for context.
- **Animate the data, not the chrome:** bars grow from the baseline, lines draw with a moving head,
  donuts sweep. 0.8-1.4 s, expo-out, 60-100 ms stagger.
- **Numbers must be readable:** tabular figures, >= 24 px at 1080p, contrast >= 4.5:1.

## Code: animated bar chart

```js
const chart = C2V.chart({
  canvas: '#chart', kind: 'bar',
  data: [18, 32, 26, 44, 38], labels: ['Q1', 'Q2', 'Q3', 'Q4', 'Q5'],
  color: '#d6ff3f', color2: '#4aa8ff', axis: '#2a3345',
  valueFormat: (v) => v + '%',
});
window.__seek = (ms) => chart.draw(ms / 1000, 0.4, 1.2);
```

## Code: animated line chart

```js
const line = C2V.chart({
  canvas: '#line', kind: 'line', data: [12, 18, 15, 24, 31, 29, 38],
  labels: ['Jan','Feb','Mar','Apr','May','Jun','Jul'], color: '#35e0ff', fill: true,
});
```

## Code: stat callout

```js
const p = C2V.core.ease.outExpo(C2V.core.seg(t, 1.2, 2.0));
C2V.infographics.count('#stat', 0, 12480, p, (v) => Math.round(v).toLocaleString('en-US'));
```

## Chart choice

| Goal | Chart |
|---|---|
| Compare categories | bar |
| Change over time | line / area |
| Part of a whole (<= 5 parts) | donut or stacked bar |
| Single headline number | stat callout |
| Distribution | histogram |
| Relationship | scatter |

## Accessibility

- Do not rely on colour alone: add labels, patterns or direct annotation.
- Keep contrast >= 3:1 for graphical elements, >= 4.5:1 for text.
- State units and the time range in the chart.

## Common mistakes

- Fake or unlabelled data presented as real.
- 3D pie charts, exploded slices, rainbow palettes.
- Truncated y-axis on bars.
- Animating every bar with the same duration and no stagger.
- Legends far from the data.
- Numbers too small to read at phone size.

## Checklist

- [ ] Data is real or clearly labelled as sample.
- [ ] Title states the insight; units and range shown.
- [ ] Bars start at zero; one accent highlights the point.
- [ ] Animation is staggered and eased; values readable at the end.
- [ ] Contrast and size pass at phone scale.
