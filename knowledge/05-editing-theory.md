# 05 — Editing Theory

**Objective.** Teach the decisions behind a cut: why one shot follows another,
where the cut lands, and what the audience should feel at that instant. Editing is
the art of choosing what to show, when to change, and what to withhold.

## Theory

Editing creates meaning by juxtaposition. Two shots side by side produce an idea
neither contains alone (Kuleshov). Continuity editing hides the cut so the viewer
stays inside the story; montage editing makes the cut visible so the viewer feels
the idea. Professional work chooses deliberately between the two.

### Core techniques

| Technique | What it accomplishes | Use when | Avoid when | Code implementation | Common mistake | Inspect | Improve |
|---|---|---|---|---|---|---|---|
| **Straight cut** | invisible time/space jump within a scene | same scene, continuous action | energy or place must change | adjacent clips, no transition | cutting on a static moment | frame before/after the cut | cut 2-4 frames earlier/later on motion |
| **Match-on-action** | hides the cut inside movement | action continues across angles | action is the point of the shot | cut mid-motion (40-60% through the gesture) | cutting before motion starts | step through frames around the cut | overlap the action by 4-8 frames |
| **Eyeline match** | viewer reads who looks at what | shot/reverse-shot, dialogue, reaction | no clear gaze direction | alternate A/B shots with consistent gaze side | flipping screen direction | check gaze direction on both frames | mirror one shot or re-block |
| **180-degree rule** | keeps spatial orientation | any scene with two subjects | deliberate disorientation | keep camera on one side of the axis | crossing the line mid-scene | draw the axis on a top-down sketch | re-order shots or insert a neutral shot |
| **30-degree rule** | avoids a jarring jump cut | cutting between angles of one subject | intentional jump cut | change angle ≥ 30° or change shot size | two near-identical angles | compare consecutive frames | cut to a wider/closer size instead |
| **J-cut** | sound leads the picture | new scene's audio starts before its image | audio is diegetic to the current shot | audio clip starts 0.3-1.0 s before its video clip | lead too long (>1.5 s) | listen at the cut | trim the audio lead |
| **L-cut** | picture changes, old sound continues | reaction over previous audio | the new shot needs its own sound | previous audio clip extends 0.3-1.0 s past its video | tail too long | listen at the cut | trim the audio tail |
| **Establishing shot** | orients place and scale | start of a scene or video | already oriented | wide shot ≥ 1.5 s before detail | skipping it in a new location | first frame of the scene | add a wide or a map/graphic |
| **Reaction shot** | shows emotional meaning | after a line or event | no emotional beat | cut to face within 0.5 s of the event | holding the reaction too long | check the beat timing | trim to the strongest 0.8-1.5 s |
| **Insert shot** | shows detail the wide cannot | product detail, text, hands | detail is already visible | 0.5-1.5 s close-up | inserting with no motivation | ask "what does this prove?" | tie it to a line or beat |
| **Cutaway** | hides a jump, buys time | fix continuity, cover an edit | overuse breaks rhythm | 1-2 s of related B-roll | cutaway unrelated to the scene | check story relevance | replace with a motivated shot |
| **Montage** | compresses time or builds an idea | training, travel, escalation | a single continuous action | 4-12 short shots on a rhythm | every shot the same length | watch the rhythm on a beat sheet | vary 0.4/0.8/1.2 s lengths |

### Pacing and rhythm

- Cut on motion, not on stillness: the eye follows movement across the cut.
- Vary shot length: a run of equal-length shots feels mechanical; alternate
  short-short-long.
- Let the audience finish reading a frame before cutting (read time = words × 0.25 + 0.4 s).
- Energy rises when cuts shorten; hold longer at emotional peaks and at the CTA.

## Selection criteria

Ask three questions at every cut: (1) What does the viewer need to know next?
(2) What do they feel now? (3) Does this cut serve the brief's objective? If the
answer is "nothing changes", the cut is decoration.

## Inputs

The beat sheet (`02-storytelling.md`), the media analysis (`03-media-analysis.md`),
and the timeline (`06-timeline-engine.md`).

## Math

- Cut on action: place the cut at 40-60% of the gesture's duration.
- J/L cut lead: 0.3-1.0 s (longer only for deliberate suspense).
- Reaction shot: 0.8-1.5 s; establishing shot: 1.5-3 s.
- Montage rhythm: 0.4-1.2 s per shot, accelerating toward the climax.
- 180° axis: keep all camera positions on one side of the line between subjects.

## Workflow

1. Lay out shots in story order (rough cut) with generous handles.
2. Mark the axis and gaze direction for every scene on a sketch.
3. Trim each cut to land on motion (match-on-action).
4. Add J/L cuts where sound should lead or linger.
5. Insert establishing/reaction/insert/cutaway shots only where they answer a question.
6. Watch the sequence once without stopping; note where attention drops.
7. Fix the weakest cut first; re-render only the affected section.

## Code

Timeline JSON for a J-cut (audio leads picture by 0.5 s):

```json
{"id": "a2", "source": "scene2.wav", "start": 2.5, "duration": 4.0, "in": 0.0},
{"id": "v2", "source": "scene2.mp4", "start": 3.0, "duration": 3.5, "in": 0.0}
```

Match-on-action cut in a scene renderer (cut at the peak of a move):

```js
const CUT = 1.85;                       // seconds, mid-gesture
window.__seek = (ms) => {
  const t = ms / 1000;
  shotA.style.opacity = t < CUT ? '1' : '0';
  shotB.style.opacity = t < CUT ? '0' : '1';
  // both shots animate the same gesture so the cut lands on motion
};
```

## Parameters

- Handles: keep 0.5-1.0 s of extra source on both sides of every cut until fine cut.
- Jump-cut tolerance: < 0.3 s of removed time reads as a glitch; > 0.5 s reads as a choice.
- Cut density: promos 0.8-2 s/shot; documentary 3-8 s/shot; montage 0.4-1.2 s/shot.

## Best practices

- Cut on motion; hold on stillness only for emphasis.
- One idea per cut; if two things change at once, split the cut.
- Sound is half the edit: J/L cuts make hard picture cuts feel smooth.
- When in doubt, cut earlier — audiences forgive fast, not boring.

## Amateur mistakes

- Cutting between two near-identical angles (violates the 30° rule).
- Crossing the 180° line mid-scene and confusing left/right.
- Equal-length shots throughout (mechanical rhythm).
- Reaction shots held too long; establishing shots skipped.
- Using a flashy transition to hide a cut that should simply be a cut.

## Failure detection

- You cannot say what changed at a cut.
- Consecutive frames look almost identical (jump cut or < 30° change).
- Screen direction flips between shots of the same action.
- Attention drops: the contact sheet shows repeated compositions.
- Audio and picture feel disconnected at a boundary (missing J/L cut).

## Corrections

| Problem | Fix |
|---|---|
| Jump cut | cut to a different shot size or add a motivated cutaway |
| Axis crossed | reorder shots or insert a neutral/establishing shot |
| Flat rhythm | shorten 2-3 shots before the climax; lengthen the payoff |
| Confusing geography | add an establishing shot or a simple diagram |
| Abrupt audio | add a 0.3-0.5 s J or L overlap |

## Checklist

- [ ] Every cut lands on motion or a deliberate beat
- [ ] Axis and gaze direction consistent per scene
- [ ] No two consecutive shots within 30° of each other
- [ ] J/L cuts used where sound should lead or linger
- [ ] Establishing, reaction, insert, cutaway shots each have a job
- [ ] Rhythm varies; climax is the fastest section

## Acceptance criteria

A first-time viewer can follow who, where and what without confusion, and can
point to the moment the piece "clicked".

## Cross-references

`02-storytelling.md`, `06-timeline-engine.md`, `07-cuts-and-transitions.md`,
`13-cinematic-camera.md`, `references/design/cinematography.md`.

## Sources

- Continuity editing and the 180°/30° rules: standard film-editing practice
  (Bordwell & Thompson, *Film Art*; Murch, *In the Blink of an Eye*).
- Montage theory: Eisenstein, *Film Form*.
- code2vid `references/quality-playbook.md` (motion and timing rules).

