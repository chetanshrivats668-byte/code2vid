# Educational Animation

## Rules that matter

- **One concept per frame.** If a frame needs two sentences to explain, split it.
- **Label every part.** A diagram without labels teaches nothing.
- **Step-by-step pacing:** hold each step >= 1.2 s; highlight the part being explained.
- **Type >= 36 px at 1080p**, contrast >= 4.5:1. Learners read while watching.
- **Semantic colour:** green = correct/positive, amber = caution, red = risk, blue = neutral info.
- **Show the mechanism**, not just the result: animate the cause, then the effect.
- **Recap at the end** with the one takeaway.

## Structure for a 15-25 s explainer

| Time | Beat | Content |
|---|---|---|
| 0-2 s | hook | the question or the surprising fact |
| 2-6 s | setup | the parts, labelled |
| 6-12 s | mechanism | animate the process step by step |
| 12-18 s | result | the outcome, with a number if real |
| 18-22 s | recap | one-line takeaway + source |

## Code: labelled diagram

```js
const d = C2V.diagram({
  canvas: '#diagram', kind: 'flow',
  nodes: [
    { id: 'a', label: 'Brief', x: 0.12, y: 0.5 },
    { id: 'b', label: 'Code',  x: 0.5,  y: 0.5 },
    { id: 'c', label: 'Render', x: 0.88, y: 0.5 },
  ],
  edges: [['a', 'b'], ['b', 'c']],
});
window.__seek = (ms) => d.draw(ms / 1000, 0.3, 1.4);
```

## Code: step highlight

```js
const STEPS = [0.5, 2.0, 3.5, 5.0];
const active = STEPS.findIndex((s, i) => t >= s && t < (STEPS[i + 1] || 99));
parts.forEach((el, i) => {
  el.style.opacity = i === active ? '1' : '0.35';
  el.style.transform = `scale(${i === active ? 1.04 : 1})`;
});
```

## Code: caption block

```css
.caption {
  position: absolute; left: 84px; right: 84px; bottom: 140px;
  font-size: 40px; line-height: 1.35; color: #f2f6fb;
  background: rgba(11,14,20,.72); padding: 24px 32px; border-radius: 16px;
}
```

## Common mistakes

- Three concepts crammed into one frame.
- Unlabelled arrows and shapes.
- Text that disappears before it can be read.
- Decorative motion competing with the explanation.
- Jargon without a plain-language gloss.
- No recap — the learner leaves with nothing to remember.

## Checklist

- [ ] One concept per frame; every part labelled.
- [ ] Each step holds >= 1.2 s; the active part is highlighted.
- [ ] Type >= 36 px, contrast >= 4.5:1.
- [ ] Semantic colours used consistently.
- [ ] Recap with the single takeaway.
- [ ] No invented facts or statistics.
