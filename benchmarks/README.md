# code2vid Benchmarks

A reproducible evaluation framework for code-rendered visual generation.

## Contents

| File | Purpose |
|---|---|
| `tasks.json` | 22 standalone prompt tasks (prompt, deliverable, canvas, checks) |
| `rubric.md` | objective metrics + subjective 0-3 scoring + A/B methodology |
| `run_benchmark.py` | harness: renders each task, runs QA, records metrics as JSON |
| `results/` | measured runs (machine, date, version, raw per-task metrics) |

## Running

```powershell
# Run tasks after adding a scene path for the task in tasks.json
python benchmarks\run_benchmark.py --crf 24

# selected tasks
python benchmarks\run_benchmark.py --task T01 T05 T09

# faster pass
python benchmarks\run_benchmark.py --mode fast
```

The harness writes `results/run-<timestamp>.json` and prints a summary. It never invents numbers:
every value comes from `render_html.py --metadata` or `qa_check.py --json`.

## Task coverage

| Category | Task | Scene implementation |
|---|---|---|
| product advertisement | T01 | — |
| cinematic title sequence | T02 | — |
| educational explainer | T03 | — |
| luxury product showcase | T04 | — |
| animated infographic | T05 | — |
| typography animation | T06 | — |
| scientific visualization | T07 | — |
| social media poster | T08 | — |
| 3D product showcase | T09 | — |
| abstract animation | T10 | — |
| YouTube thumbnail | T11 | – |
| logo animation | T12 | – |
| animated chart | T13 | – |
| physics simulation | T14 | – |
| mathematical animation | T15 | – |
| website product demonstration | T16 | – |
| editorial poster | T17 | – |
| data story | T18 | – |
| retro poster | T19 | – |
| isometric diagram | T20 | – |
| character animation | T21 | – |
| loop animation | T22 | – |

All tasks are standalone prompts for A/B evaluation. The harness reports them as `no-scene` until
an implementation is supplied for a particular benchmark task.

## What the harness measures

Per task: render success, render time, encode time, wall time, output bytes, frame count, fps,
duration, codec, page errors, and the QA summary (P0/P1/P2 counts and issue codes).

It does **not** measure: prompt adherence, visual quality, text accuracy or token consumption —
those need a human or vision model (see `rubric.md`).

## Comparing agents with and without code2vid

See `rubric.md` § "A/B methodology". In short: same model, same prompt, one arm with the skill and
one without, blind scoring, report failures as failures.

## Honest limitations

- Scene implementations can be supplied per task when a rendering baseline is needed.
- Timings depend on the machine. Always compare runs from the same machine.
- Subjective scores in `results/` (if any) are single-rater unless stated otherwise.
