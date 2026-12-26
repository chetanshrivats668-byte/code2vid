# Quality Modes

`--mode` changes the **production workflow and render defaults**, not just resolution.
Explicit flags always win over the mode.

| Mode | Still defaults | Video defaults | Workflow expectation |
|---|---|---|---|
| `fast` | scale 1.5, JPEG q92 | CRF 20, preset veryfast, JPEG frames q90 | 1 preview pass; automated QA only; no key frames |
| `balanced` | scale 2, JPEG q92 | CRF 17, preset medium, JPEG frames q95 | 1-2 passes; QA + visual check of the final frame |
| `professional` | scale 2, supersample 2 | CRF 15, preset slow, supersample 2 | 2-3 passes; QA + key frames at each beat |
| `cinematic` | scale 2, supersample 2 | CRF 14, preset slow, supersample 2, motion blur 4 | 3 passes; key frames at every beat; audio checked |

## What each mode means in practice

### fast
- Use while iterating on layout and copy. Render at 720p or scale 1.5.
- Skip supersampling and motion blur. One QA run, fix only P0.
- Do **not** deliver a `fast` render unless the user asked for a quick draft.

### balanced (default)
- The normal deliverable: 2x stills, CRF 17 video, 30 fps.
- Run `qa_check.py`, look at the final frame, fix P0/P1, re-render once.

### professional
- Supersampling (2x render, Lanczos downsample) smooths edges on type and thin strokes.
- CRF 15 + `slow` preset for cleaner gradients.
- Render key frames at each beat and inspect them at full resolution.
- Expect ~4x the render time of `balanced` for video (supersample = 4x pixels).

### cinematic
- Adds 180-degree shutter motion blur (`--motion-blur 4`): 4 sub-frames per frame, averaged.
- 4x sub-frames x 4x pixels = up to 16x the render cost of `balanced`. Budget accordingly:
  draft in `balanced`, render the final in `cinematic`.
- Inspect every beat's key frame; check the end hold and audio sync.

## Cost reference (measured on a 12-core Windows machine, 1080x1920, 30 fps)

| Mode | 8 s clip (240 frames) | Notes |
|---|---|---|
| fast | ~10 s render | 720p-ish, veryfast |
| balanced | ~34 s render (workers=1) / ~10 s (workers=4) | JPEG frames, CRF 17 |
| professional | ~2-4 min | supersample 2 (4x pixels) |
| cinematic | ~8-15 min | supersample 2 + motion blur 4 |

Numbers are indicative; measure on your machine with `--metadata` (it records `render_s` and
`encode_s`).

## Choosing a mode

- Drafting / exploring: `fast`.
- Normal user request: `balanced`.
- Client-facing or print-like still: `professional`.
- Hero video, title sequence, anything with fast motion: `cinematic`.

## Mode + flags

```powershell
# cinematic defaults, but 60 fps and a lighter encode
python scripts\render_html.py --html teaser.html --out teaser.mp4 `
  --width 1080 --height 1920 --duration 6 --mode cinematic --fps 60 --crf 16

# professional still without supersampling (faster)
python scripts\render_html.py --html poster.html --out poster.png `
  --width 1080 --height 1350 --mode professional --supersample 1
```

## Checklist

- [ ] Mode chosen deliberately and stated in the final reply.
- [ ] Drafts rendered in `fast`; final in `balanced` or higher.
- [ ] `professional`/`cinematic` renders inspected at full resolution (key frames).
- [ ] Render time budgeted before starting a `cinematic` video.
