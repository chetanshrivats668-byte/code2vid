# code2vid

A skill that lets AI agents make images and videos by **writing code and rendering it**, with no image or video generation model.

The agent builds a scene in HTML, CSS, SVG, canvas or WebGL. A render script turns it into PNG, JPG, WebP, MP4, WebM or GIF.

## Why code instead of a generation model

- Text comes out exactly as written
- Brand colors and layout are precise
- The same scene gives the same result
- A small edit changes only what you asked for

## What it's good for

Posters, social posts, reels, thumbnails, explainers, logo animations, motion graphics and animated charts.

It is **not** suited to photorealistic people, animals or places.

## Requirements

- Python 3.9 or newer
- [ffmpeg](https://ffmpeg.org/download.html)
- Pillow and Playwright:

```bash
pip install pillow playwright
playwright install chromium
```

## Use it with an AI agent

1. Clone or download this repository.
2. Put the folder where your agent can read it and run code.
3. Ask for what you want:

> Read code2vid/SKILL.md and follow it. Make a 6 second Instagram reel announcing that my chai stall "Kulhad Corner" opens on 1 January.

## Try the renderer yourself

Run these from the repository folder. They use the starter scene.

```bash
# Find errors and layout problems
python scripts/render.py assets/scene.html --check

# Preview 12 frames in one picture
python scripts/render.py assets/scene.html --sheet 12 -o sheet.png

# Render the video
python scripts/render.py assets/scene.html -o demo.mp4 --motion-blur 4

# Save a single frame at double resolution
python scripts/render.py assets/scene.html --still 2 -o frame.png --scale 2
```

| Option | What it does |
|---|---|
| `--audio music.mp3` | Adds a soundtrack to a video |
| `--motion-blur 4` | Smooths fast movement (renders about 4x slower) |
| `--scale 2` | Doubles the output size |
| `--supersample 2` | Gives smoother edges |
| `--transparent` | Keeps a transparent background (PNG and WebP) |
| `--allow-net` | Lets a scene load web addresses (blocked by default) |

Run `python scripts/render.py --help` for the full list.

## How a scene works

A scene is an HTML file that declares its size and length, and draws itself at any given time `t`:

```js
window.SCENE = { width: 1080, height: 1920, fps: 30, duration: 6 };  // duration 0 = still image
window.renderFrame = (t) => { /* draw the picture at t seconds */ };
```

The picture must depend only on `t`, so avoid timers, `Date.now()` and `Math.random()`.

## Project structure

```
code2vid/
├── SKILL.md              # Instructions the agent follows
├── references/
│   ├── quality.md        # Design and motion rules, review list
│   └── techniques.md     # Grain, camera, transitions, characters, charts
├── assets/
│   └── scene.html        # Starter scene
└── scripts/
    └── render.py         # Renderer and checker
```

## Safety note

A scene is code that runs in a browser on your machine. Only render scenes you trust, ideally in a sandbox or container.
