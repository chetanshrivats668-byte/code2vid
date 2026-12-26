# Benchmark Rubric

Two kinds of measurement: **objective** (a script can produce it) and **subjective** (a human or a
vision model scores it). Report both, never mix them.

## Objective metrics (produced by `run_benchmark.py`)

| Metric | How it is measured |
|---|---|
| Rendering success | exit code 0 from `render_html.py` |
| QA result | `qa_check.py --json` → `ok`, `summary.P0/P1/P2` |
| Determinism | `qa_check.py` renders the same time twice and diffs (P0 `not-deterministic`) |
| Blank / frozen frames | `qa_check.py` stddev + frame diff |
| Render time | `metadata.result.render_s` |
| Encode time | `metadata.result.encode_s` |
| Total time | `metadata.elapsed_s` |
| Output size | `metadata.output.bytes` |
| Frame count / fps / duration | `metadata.result.probe` |
| Page errors | `metadata.errors[]` |
| Token consumption | agent-reported (not measurable by the harness) |

## Subjective scores (0-3 each)

Score from the rendered output, not the source.

| Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| **Prompt adherence** | wrong deliverable | partially matches | matches | matches exactly, nothing extra |
| **Visual quality** | amateur | acceptable | professional | portfolio-grade |
| **Text accuracy** | wrong/missing | minor errors | correct | correct and well typeset |
| **Composition** | no focal point | weak hierarchy | clear hierarchy | decisive, obvious order |
| **Motion** (video) | linear/robotic | some easing | eased + staggered | one hero move, perfect timing |
| **Craft detail** | generic | one specific detail | content-specific | nothing generic anywhere |

Target: >= 2 on every dimension; >= 3 on prompt adherence and text accuracy.

## A/B methodology (with vs without code2vid)

1. Use the same model, temperature and system prompt for both arms.
2. Arm A: the agent has the code2vid skill installed. Arm B: it does not (it may still write code,
   but has no workflow, QA script, components or design references).
3. Give each arm the same task prompt from `tasks.json`, verbatim, with no extra hints.
4. Record: wall-clock time, tokens (if available), whether a rendered file was produced, and the
   objective metrics above.
5. Score the outputs blind (shuffle A/B) on the subjective rubric.
6. Report per-task and aggregate. Report failures as failures — a task the agent could not complete
   is a data point, not something to hide.

## What not to do

- Do not report numbers you did not measure.
- Do not compare runs on different machines without saying so.
- Do not score your own output as "3" without a second opinion when possible.
- Do not drop tasks that failed.

## Reference results

`results/` holds measured runs. Each file records the machine, date, code2vid version and the raw
per-task metrics so anyone can re-run and compare.
