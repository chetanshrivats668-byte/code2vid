# Security & Reliability

Generated scene code is treated as **untrusted input**. This document describes exactly what the
renderer does and does not protect against — no more.

## What the renderer enforces

| Control | Behaviour |
|---|---|
| Network isolation | The scene is served from a virtual origin (`http://code2vid.local/`). Any request to another origin is **aborted and reported** (`blocked external request: ...`). `--allow-net` opts out. |
| Filesystem scope | Only files inside the scene's folder, the skill's `assets/` folder (`/__skill__/...`) and any `--asset-root` are served. Path traversal (`../`) is resolved and rejected. |
| Missing assets | A 404 is returned and reported (`missing file: ...`), so a broken asset never fails silently. |
| JS errors | `pageerror` and `console.error` are captured and reported as `WARN`; `--strict` makes them fatal (`E_PAGE_ERROR`). |
| Resource limits | `--max-pixels` (default 40 MP), `--max-frames` (default 7200), `--timeout` (page load), `--frame-timeout`, validated ranges for width/height/fps/crf/scale/supersample/motion-blur. |
| Argument validation | Output extension, even dimensions for video, duration bounds, audio file existence, key-times format. Usage errors exit 2 with `E_BAD_ARGS`. |
| No shell | ffmpeg/ffprobe are invoked with an argument list (`subprocess.run([...])`), never `shell=True`. |
| No installs | The renderer never installs packages or downloads browsers. |

## What it does NOT do

- **It is not a hardened sandbox.** The page runs inside headless Chrome with normal browser
  privileges. A malicious scene could still consume CPU/memory or crash the browser process.
- **It does not isolate the filesystem beyond the served roots.** Chrome itself can read local files
  the OS user can read if a scene uses `file://` URLs directly — the route handler only governs
  requests that go through the page's network stack.
- **It does not scan for malicious code.** Review scene code you did not write.
- **`--allow-net` disables the network control entirely.**

If you need a real sandbox, run the renderer inside a container or VM with no network and a
read-only mount of the scene folder.

## Recommended practice

1. Keep scenes self-contained: assets next to the HTML, no remote URLs.
2. Run with `--strict` in CI so JS errors and blocked requests fail the build.
3. Do not pass `--allow-net` unless the user explicitly asked for a remote asset.
4. Do not put credentials, tokens or private URLs in scene files — they end up in the source you
   deliver.
5. Treat user-supplied HTML/JS as code: read it before rendering.

## Error codes

| Code | Exit | Meaning |
|---|---|---|
| `E_BAD_ARGS` | 2 | Invalid or missing argument, unsupported extension, out-of-range value |
| `E_NO_PLAYWRIGHT` | 1 | Python `playwright` package missing |
| `E_NO_BROWSER` | 1 | No Chrome/Edge/Chromium could be launched |
| `E_NO_FFMPEG` | 1 | ffmpeg not found (frames are kept) |
| `E_FFMPEG_FAIL` | 1 | ffmpeg returned non-zero (frames are kept) |
| `E_NO_SEEK` | 1 | Video page has no `__seek`, CSS/Web Animations or SVG SMIL |
| `E_PAGE_ERROR` | 1 | `__seek` threw, or `--strict` with captured page errors |
| `E_NO_PILLOW` | 1 | `--supersample` needs Pillow |
| `E_TIMEOUT` | 1 | Page load or frame capture exceeded the timeout |

## Reporting

Every run prints `[code2vid] WARN <kind>: <message>` for captured page problems and
`[code2vid] ERROR <code>: <message>` plus a `HINT:` line for failures. `--metadata PATH` writes the
same information as JSON (including `errors[]`), which is what the benchmark harness reads.
