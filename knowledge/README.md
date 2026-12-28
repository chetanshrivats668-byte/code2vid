# code2vid Knowledge Library

Professional editing intelligence for AI agents. Each numbered document is a
deep-dive written in a consistent 16-section format:

1. Objective · 2. Theory · 3. Selection criteria · 4. Inputs · 5. Math ·
6. Workflow · 7. Code · 8. Parameters · 9. Best practices · 10. Amateur mistakes ·
11. Failure detection · 12. Corrections · 13. Checklist · 14. Acceptance criteria ·
15. Cross-references · 16. Sources

Read only what the task needs (progressive disclosure). The operational docs
(commands, QA, security, platform notes) live in `references/`; craft docs live in
`references/design/`; genre playbooks live in `knowledge/genres/`.

## Index

| # | Document | Use when |
|---|---|---|
| 01 | [creative-brief.md](01-creative-brief.md) | starting any project: audience, platform, duration, tone, assumptions |
| 02 | [storytelling.md](02-storytelling.md) | structuring a narrative: hook, setup, escalation, payoff |
| 03 | [media-analysis.md](03-media-analysis.md) | inspecting user footage before editing (`scripts/media_analyze.py`) |
| 04 | `references/design/storyboarding.md` | shot lists, storyboard frames, beat sheets |
| 05 | [editing-theory.md](05-editing-theory.md) | continuity, 180°/30° rules, match-on-action, J/L cuts, montage |
| 06 | [timeline-engine.md](06-timeline-engine.md) | multi-track editing with `scripts/timeline.py` + `render_timeline.py` |
| 07 | [cuts-and-transitions.md](07-cuts-and-transitions.md) | choosing and implementing cuts and transitions |
| 08 | [animation-curves.md](08-animation-curves.md) | easing, springs, anticipation, overshoot, motion feel |
| 09 | `references/design/motion-graphics.md` | motion design systems, kinetic type, infographic motion |
| 10 | `references/design/typography.md` | type hierarchy, pairing, spacing, kinetic typography |
| 11 | `references/design/composition.md`, `color.md`, `grid-spacing.md` | layout, grids, colour harmony |
| 12 | `references/design/generative-art.md` | procedural patterns, particles, noise, flow fields |
| 13 | [cinematic-camera.md](13-cinematic-camera.md) | camera moves, focal length, blocking, rack focus |
| 14 | `references/design/graphics-2d-3d.md` + `assets/three/` | 3D scenes, GLB/glTF models, Three.js templates |
| 15 | [masking-and-tracking.md](15-masking-and-tracking.md) | masks, keys, tracking, screen replacement |
| 16 | [compositing.md](16-compositing.md) | layering, alpha, blend modes, colour-space-safe compositing |
| 17 | `references/design/shaders-vfx.md` | shaders, glow, particles, procedural VFX |
| 18 | `references/design/animation-principles.md` + `assets/components/physics.js` | physics-based motion |
| 19 | [color-science.md](19-color-science.md) | colour spaces, gamma, Rec.709/sRGB, tone mapping |
| 20 | [color-grading.md](20-color-grading.md) | correction vs grading, LUTs, curves, shot matching (`scripts/color_tools.py`) |
| 21 | [audio-mixing.md](21-audio-mixing.md) | dialogue/music/SFX levels, ducking, loudness (`scripts/audio_tools.py`) |
| 22 | [beat-synchronization.md](22-beat-synchronization.md) | beat/onset sync for cuts and motion (`scripts/music_sync.py`) |
| 23 | [subtitles.md](23-subtitles.md) | SRT/VTT captions, burn-in, reading speed (`scripts/subtitles.py`) |
| 24 | `references/quality-modes.md` + `references/quality-playbook.md` | quality modes and craft rules |
| 25 | [temporal-consistency.md](25-temporal-consistency.md) | flicker, jitter, duplicates, loop breaks |
| 26 | `references/qa-checklist.md` + `scripts/inspect_video.py` | inspection loop and delivery gate |
| 27 | [self-correction.md](27-self-correction.md) | iterative refinement: detect → fix → compare → keep/revert |
| 28 | `references/render-recipes.md` + `presets/export-profiles.json` | export formats, profiles, verification |
| 29 | `references/render-recipes.md` §9 + `references/platform-notes.md` | troubleshooting |

## Genre playbooks (`knowledge/genres/`)

01 product advertisement · 02 luxury brand · 03 YouTube long-form · 04 short-form
vertical · 05 documentary · 06 gaming montage · 07 anime-style (authorized media) ·
08 music video · 09 educational explainer · 10 mathematical animation ·
11 corporate motion graphics · 12 technology launch · 13 trailer ·
14 animated presentation · 15 data visualization

## The two rendering engines

| Engine | Script | Use for |
|---|---|---|
| Scene renderer | `scripts/render_html.py` | original code-authored visuals: HTML/CSS/SVG/Canvas/WebGL/Three.js → PNG/MP4/WebM/GIF |
| Timeline renderer | `scripts/render_timeline.py` | editing real footage, images, text, audio from a timeline JSON |

They compose: render a scene to MP4 with `render_html.py`, then use it as a clip in
a timeline. Complex keyframed motion belongs in HTML scenes; cutting, trimming,
mixing and transitions belong in the timeline.
