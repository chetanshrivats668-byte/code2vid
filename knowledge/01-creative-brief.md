# 01 — Creative Brief

**Objective.** Turn a vague request into a written brief that fixes every decision
the edit depends on — before any code is written. A brief that is wrong wastes the
whole render; a brief that is missing forces guesswork mid-edit.

## Theory

Every video is a contract with an audience. The brief records that contract:
who watches, where, for how long, what they should feel, and what they should do
afterwards. Professional editors never start cutting without one; they write it in
minutes and revise it when the client changes their mind.

## Selection criteria (what to resolve)

| Field | Why it matters | Default if missing |
|---|---|---|
| Audience | vocabulary, pace, references | general audience |
| Platform | aspect ratio, safe areas, loudness, duration norms | 16:9 web |
| Duration | shot count, pacing, structure | 6 s promo / 30-60 s explainer |
| Aspect ratio | composition, text placement | 16:9 (1920x1080) |
| Resolution / fps | render cost, motion smoothness | 1080p / 30 fps |
| Style | references, palette, typography | match the brand or genre |
| Tone | emotional arc | confident, calm |
| Assets | what exists vs. what must be generated | code-generated |
| Narrative objective | one sentence: "after watching, the viewer ___" | inform + persuade |
| Audio | music, voice, SFX, silence | silent or light music |
| Brand | colours, fonts, logo, legal lines | none |
| Delivery | codec, file, platform specs | MP4 H.264, platform profile |

## Inputs

The user's message, any attached media, brand assets, and prior context. When a
field is missing and would change the whole piece, ask once; otherwise assume and
**record the assumption** in the brief and the final reply.

## Math

Read time: `seconds = words × 0.25 + 0.4` (comfortable reading at ~4 words/s).
Shot count for a promo: `shots ≈ duration / 1.5` (1-2 s per shot at 30 fps).
Minimum hold for a CTA or logo: 1.2 s. Hook window: first 1-2 s must show the
subject or the promise.

## Workflow

1. Extract every explicit requirement from the request (copy verbatim, sizes, duration).
2. Fill the table above; mark assumed fields with `(assumed)`.
3. Write the one-sentence narrative objective.
4. List assets: provided files, generated visuals, generated or licensed audio.
5. Choose the engine: scene renderer (original visuals) vs. timeline renderer (footage).
6. Save the brief as `creative-brief.json` next to the project (see Output contract).

## Code

```json
{
  "slug": "ember-oak-teaser",
  "audience": "specialty coffee buyers, 25-40",
  "platform": "instagram-reels",
  "aspect": "9:16", "width": 1080, "height": 1920, "fps": 30, "duration": 6,
  "style": "premium-product", "tone": "warm, confident",
  "objective": "after watching, the viewer remembers 'roasted in small batches'",
  "copy": {"headline": "Roasted in small batches", "cta": "Shop now"},
  "assets": {"provided": [], "generated": ["orb hero", "grain"], "audio": "synthesized pad"},
  "assumptions": ["no brand font supplied -> Segoe UI / Georgia", "silent-safe: music optional"],
  "engine": "scene",
  "delivery": {"profile": "vertical-1080p", "loudnorm": -14}
}
```

## Parameters

Duration drives everything: 6 s = 3-4 beats; 15 s = 5-7 beats; 30 s = 8-12 beats;
60 s = 12-20 beats. When the user gives copy but no duration, compute from read
time and round up to the nearest beat.

## Best practices

- Quote the user's copy verbatim in the brief; never paraphrase marketing lines.
- Write the objective as an outcome, not a topic ("viewer books a demo", not "about the product").
- Decide the platform before the aspect ratio — platforms imply safe areas and loudness.
- Record assumptions explicitly so the final reply can repeat them honestly.

## Amateur mistakes

- Starting to render before knowing the duration or aspect ratio.
- Inventing statistics, prices, dates or testimonials to fill space.
- Treating "make it cinematic" as a style choice without a reference or a palette.
- Ignoring the platform's safe areas (9:16: top 12%, bottom 25%, right 6%).

## Failure detection

- The brief has fields marked "TBD" that affect layout (copy length, aspect).
- The objective cannot be stated in one sentence.
- Copy in the brief differs from the user's message.

## Corrections

Re-read the original request line by line and diff it against the brief. Fix copy
first, then duration/aspect, then style. If a missing answer would change the whole
piece, ask one focused question; otherwise pick the default and mark it assumed.

## Checklist

- [ ] Every explicit user requirement captured verbatim
- [ ] Audience, platform, aspect, duration, fps, tone decided
- [ ] One-sentence objective written
- [ ] Assets listed (provided / generated / audio)
- [ ] Engine chosen (scene vs. timeline)
- [ ] Assumptions recorded

## Acceptance criteria

A different editor could start the project from this brief alone and produce a
piece the user would recognise as the one they asked for.

## Cross-references

`02-storytelling.md` (structure), `references/quality-playbook.md` (spec template),
`knowledge/genres/` (per-genre defaults), `SKILL.md` workflow step 1.

## Sources

- code2vid `SKILL.md` workflow; `references/quality-playbook.md` §1 spec template.
- Read-time heuristic: common caption/typography practice (see `23-subtitles.md`).
