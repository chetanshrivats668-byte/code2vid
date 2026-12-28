# 13 — Cinematic Camera

**Objective.** Move the camera with purpose: choose the right move, focal length
and blocking for the story beat, and implement it in 2D scenes, 3D scenes or
footage edits — while knowing which is which.

## Theory

A camera move is a sentence about the subject: a push-in says "look closer", a
pull-back says "see the whole", an orbit says "this object is worth examining",
a crane says "the world is bigger than this". Focal length controls perspective:
wide (24-35 mm) exaggerates depth and speed; long (85-135 mm) compresses and
isolates. Real 3D camera movement changes perspective; a 2D crop/scale animation
only zooms the image — it cannot reveal new parallax.

## Selection criteria

| Move | Purpose | Use when | Avoid when | 2D implementation | 3D implementation |
|---|---|---|---|---|---|
| Dolly in / push | draw attention, build intimacy | reveal, emphasis | already close | `move:'dolly'`, amount 0.04-0.08 | camera z −= d |
| Dolly out / pull | reveal context | ending, scale | tension | negative amount | camera z += d |
| Truck (slide) | follow lateral action | subject moves sideways | static subject | `move:'truck'` | camera x += d |
| Pedestal | rise/fall vertically | reveal height | no vertical subject | `move:'pedestal'` | camera y += d |
| Pan / tilt | look across a scene | wide environment | fast action | `move:'pan'/'tilt'` | camera rotation |
| Orbit | examine an object | product, hero | dialogue | `move:'orbit'` | rotate around target |
| Crane | reveal scale | establishing, finale | intimate scenes | `move:'crane'` | camera y + tilt |
| Tracking / follow | stay with subject | movement, chase | static scenes | `move:'follow'` | camera follows path |
| Rack focus | shift attention | two subjects, depth | flat 2D scenes | `rackFocus` blur | DOF focus distance |
| Macro | show detail | product texture | wide context | scale + crop | close camera + long lens |
| Handheld | energy, realism | documentary, action | luxury, corporate | `shake: 2-4` | noise on rotation |
| Establishing | orient | scene start | already oriented | wide shot + slow push | wide lens, high angle |

## Inputs

The subject's position and size, the beat's intent, the canvas aspect ratio, and
the camera component (`assets/components/camera.js`) or a Three.js camera.

## Math

- Focal-length zoom: `scale = focal_to / focal_from` (35 → 85 mm ≈ 2.43×).
- Field of view: `fov = 2·atan(sensor/2 / focal)`; 36 mm sensor, 35 mm lens ≈ 54°.
- Push-in: `scale = 1 + amount·p`, amount 0.04-0.08 over the shot.
- Orbit: `x = sin(θ)·r`, `z = cos(θ)·r`, `θ = θ0 + ω·t`.
- Rack focus: blur `lerp(from, to, ease(seg(t, at, at+dur)))`.
- Parallax: layer offset = `pan × depth` (background 0.2, mid 0.5, foreground 1.0).

## Workflow

1. Name the beat's intent; pick one move from the table.
2. Choose the lens: wide for scale/speed, long for isolation/compression.
3. Set the move's amount and duration (slow: 0.04-0.08 push over the shot).
4. Add parallax layers in 2D scenes so the move reads as depth, not zoom.
5. For footage: decide whether the source already has camera movement; if not,
   a digital push-in is a crop animation — say so honestly.
6. Inspect frames at start/mid/end; check the subject stays in frame and the
   move never reverses direction mid-shot.

## Code

2D scene (camera component):

```js
const cam = C2V.camera('#stage', { move: 'dolly', amount: 0.06 });
const cam2 = C2V.camera('#stage', {
  move: 'truck', amount: 40,
  parallax: [{ el: '#bg', depth: 0.2 }, { el: '#fg', depth: 1.0 }],
  rackFocus: { from: 0, to: 6, at: 0.55, dur: 0.4 },
});
window.__seek = (ms) => cam.apply(ms / 1000, DURATION);
```

3D scene (Three.js): see `assets/three/turntable.html` — orbit + push-in:

```js
camera.position.set(Math.sin(t * 0.22) * 0.9, 0.55, BASE_DIST * (1 - 0.08 * t / 6));
camera.lookAt(0, 0.05, 0);
```

## Parameters

- Push-in: 1.04-1.08 over 4-8 s. Faster than 1.15 reads as a zoom, not a dolly.
- Pan/truck: 2-4% of frame width over the shot.
- Orbit: 0.2-0.4 rad/s for products; 0.05-0.15 rad/s for cinematic reveals.
- Shake: 1-4 px amplitude, deterministic sine mix (never random per frame).
- Rack focus: 0.3-0.5 s transition; blur 4-8 px at 1080p.

## Best practices

- One move per shot; let it finish before the cut.
- Motivate the move: start on the subject, end on the detail (or reverse).
- Keep the horizon/vertical stable unless the move is a deliberate tilt.
- In 2D, add parallax layers so a push-in does not look like a flat zoom.
- For footage, distinguish real camera movement from digital crop animation.

## Amateur mistakes

- Spinning orbits on every product (disorienting, no focal point).
- Fast zooms with no motivation (reads amateur).
- Camera shake on luxury/corporate content.
- Moves that reverse direction mid-shot (indecisive).
- Calling a 2D crop a "dolly" — it has no parallax.

## Failure detection

- Subject drifts out of frame or off the safe area.
- Move speed changes direction without a beat.
- Parallax absent: background and foreground move identically (flat zoom).
- Motion blur missing on fast moves (strobing at 30 fps).
- Contact sheet shows the same framing at start and end (move too small).

## Corrections

| Problem | Fix |
|---|---|
| Flat zoom | add parallax layers or switch to a 3D scene |
| Disorienting orbit | slow to 0.15 rad/s, reduce angle, add a hold |
| Subject leaves frame | reduce amount or re-centre the origin |
| Strobing | enable `--motion-blur 4` (scene renderer) or slow the move |
| Indecisive move | pick one direction; remove the reversal |

## Checklist

- [ ] One motivated move per shot
- [ ] Focal length / amount chosen from the table
- [ ] Parallax present in 2D scenes
- [ ] Subject stays in frame and safe area
- [ ] Start/mid/end frames inspected
- [ ] Footage vs. digital crop labelled honestly

## Acceptance criteria

The move serves the beat, the subject stays composed throughout, and a viewer
would describe the shot as "pushing in on the product", not "zooming".

## Cross-references

`assets/components/camera.js`, `assets/three/*.html`, `05-editing-theory.md`,
`references/design/cinematography.md`, `references/design/lighting.md`.

## Sources

- Focal length / FOV: standard optics (`fov = 2·atan(sensor/2f)`).
- code2vid `references/design/cinematography.md`; `assets/components/camera.js`.

