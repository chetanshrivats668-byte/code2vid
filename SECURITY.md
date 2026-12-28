# Security

code2vid renders code and edits local media. It is a local tool, not a service.
This document states what the scripts do and do not protect against.

## What the renderer does

- **Scene renderer (`scripts/render_html.py`)** serves the scene from a virtual
  origin (`http://code2vid.local/`) through a request interceptor that only
  resolves files inside the scene folder, the skill's `assets/` (`/__skill__/…`)
  and any `--asset-root`. External requests are aborted and reported; `--allow-net`
  opts in.
- **Limits**: `--max-pixels`, `--max-frames`, `--frame-timeout`, `--timeout`
  bound memory and runtime; width/height/fps/crf/scale are range-validated.
- **Subprocesses**: ffmpeg/ffprobe are invoked with argument lists (no shell),
  with timeouts on long operations.
- **Timeline renderer (`scripts/render_timeline.py`)** reads only the sources
  referenced by the timeline JSON (relative to the timeline file or absolute
  paths the user wrote). It does not fetch anything from the network.

## What it does not do

- The scene renderer is **not an OS sandbox**: the page runs with normal browser
  privileges inside headless Chrome. The request interceptor is a containment
  layer against accidental network/asset access, not a security boundary.
- The timeline renderer will read any local file path a timeline references.
  Treat timeline JSON from untrusted sources like any untrusted script.
- No static inspection of generated code is performed; generated HTML/JS is
  executed as written.
- No secrets are stored or transmitted by any script.

## Handling untrusted media

- Generated code and external media are treated as untrusted input: keep
  `--allow-net` off, keep `--asset-root` scoped to the project folder, and do
  not run timelines that reference paths outside the project you were given.
- Preserve original footage: code2vid never modifies source files; outputs are
  written to new paths.
- Do not delete unrelated user files; scripts only write to the paths you pass.

## Reporting

Open an issue in the repository with reproduction steps. Do not include private
media or credentials in reports.
