# Benchmark results

Measured runs of `benchmarks/run_benchmark.py`. Every number here was produced by the harness on
the machine recorded in the file — nothing is estimated.

## Files

| File | What it is |
|---|---|
| `run-2026-12-26.json` | 10 tasks with reference scenes, CRF 24, default mode |
| `output/` | rendered outputs from the harness (git-ignored) |

## Machine (run-2026-12-26)

- Windows 11, 12 logical CPUs, Python 3.11.9
- Playwright 1.66.0, Chrome (channel), ffmpeg 9.1
- code2vid 2.0.0

## Summary (run-2026-12-26)

| Metric | Value |
|---|---|
| Tasks in suite | 22 |
| Tasks with a reference scene | 10 |
| Tasks run | 10 |
| Render failures | 0 |
| QA clean (P0 = 0 and P1 = 0) | 10 / 10 |
| Total render time | 224.0 s |
| Total encode time | 74.4 s |
| Total output | 5.9 MB |

### Per task

| ID | Category | Render | Encode | Output | QA |
|---|---|---|---|---|---|
| T01 | product advertisement | 39.9 s | 14.8 s | 505 KB | P0 0 / P1 0 |
| T02 | cinematic title sequence | 72.6 s | 9.0 s | 698 KB | P0 0 / P1 0 |
| T03 | educational explainer | 23.1 s | 11.3 s | 977 KB | P0 0 / P1 0 |
| T04 | luxury product showcase | 3.6 s | – | 623 KB | P0 0 / P1 0 |
| T05 | animated infographic | 25.8 s | 15.6 s | 450 KB | P0 0 / P1 0 |
| T06 | typography animation | 17.4 s | 5.5 s | 158 KB | P0 0 / P1 0 |
| T07 | scientific visualization | 19.7 s | 12.4 s | 742 KB | P0 0 / P1 0 |
| T08 | social media poster | 2.2 s | – | 545 KB | P0 0 / P1 0 |
| T09 | 3D product showcase | 9.1 s | 2.4 s | 310 KB | P0 0 / P1 0 |
| T10 | abstract animation | 10.7 s | 3.5 s | 779 KB | P0 0 / P1 0 |

T11-T22 have no reference scene yet and are reported as `no-scene` (they remain valid prompts for
A/B evaluation).

Notes on the numbers:
- T02 is the slowest: 320-star canvas redrawn every frame at 1920x1080.
- Stills (T04, T08) have no encode step.
- Timings include browser startup and page load; they are wall-clock, not CPU time.
- The run was executed while other work was happening on the same machine, so treat these as
  upper bounds; re-run on an idle machine for cleaner numbers.

## Parallel rendering benchmark

Separate measurement, same machine, 1080x1920, 30 fps, 240 frames (8 s), `tests/fixtures/video.html`:

| Workers | Render time | Throughput | Speed-up |
|---|---|---|---|
| 1 | 34.04 s | 7.05 fps | 1.00x |
| 2 | 18.37 s | 13.06 fps | 1.85x |
| 4 | 9.76 s | 24.59 fps | 3.49x |
| 4 + `--gpu` | 25.22 s | 9.52 fps | 0.74x (slower) |

Notes:
- `--gpu` (ANGLE hardware rasterization) was **slower** than the default software path on this
  machine. It stays opt-in.
- A 4 s clip (120 frames) showed almost no gain at 4 workers because browser startup dominated;
  parallelism pays off from ~150 frames upward.
- `--cache-dir` makes a re-render with unchanged frames near-instant (frames are reused).

## Reproducing

```powershell
python benchmarks\run_benchmark.py --crf 24 --out benchmarks\results\run-<date>.json
```

Compare only runs from the same machine and the same code2vid version.
