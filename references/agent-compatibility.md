# Agent Compatibility

This skill is a folder of Markdown + Python + JS/CSS. Any agent that can read files and run shell
commands can use it. What differs is how the skill is discovered and how images are inspected.

## Tested vs expected

| Agent | Status | Notes |
|---|---|---|
| Cline (VS Code) | **Tested** | SKILL.md read directly; `read_files` used to inspect PNG/JPG; PowerShell commands verified on Windows 11, Python 3.11, Playwright 1.66, ffmpeg 9.1 |
| Claude Code | Expected | Reads `SKILL.md` from `.claude/skills/code2vid/`; image inspection via the Read tool |
| Codex CLI | Expected | Copy the folder to `~/.codex/skills/code2vid/`; vision depends on the model |
| Cursor | Expected | Add the folder as a project rule/skill; image inspection via the editor |
| Other agents | Expected | Any agent with file read + shell + (optionally) image viewing |

"Tested" means the full workflow (author -> render -> QA -> inspect -> fix -> deliver) was run in
this repository on the stated platform. "Expected" means the files follow the Agent Skills layout
(`SKILL.md` with `name`/`description` frontmatter + `references/`, `scripts/`, `assets/`) and should
work, but was not verified here.

## Installing

Copy or symlink this folder into your agent's skills directory:

```
.claude/skills/code2vid/      (Claude Code)
~/.codex/skills/code2vid/     (Codex CLI)
~/.claude/skills/code2vid/    (Claude Desktop / other)
```

Or point the agent at the folder directly — `SKILL.md` is the entry point.

## Vision capability

- **With vision:** follow workflow step 8 — open the PNG / contact sheet / key frames and fix what
  you see. This is where most of the quality comes from.
- **Without vision:** rely on `scripts/qa_check.py` (layout, contrast, blank/frozen frames,
  determinism, file specs) and state clearly in the reply that the output was not visually
  inspected. Never claim a piece is "verified" without looking at it.

## Requirements per agent

| Requirement | Needed for | Fallback |
|---|---|---|
| Python 3.9+ | renderer + QA | none |
| `playwright` (pip) | HTML rendering | manual Chrome/Edge headless still; Pillow route |
| Chrome or Edge installed | rendering | `python -m playwright install chromium` (ask first) |
| `ffmpeg` + `ffprobe` | video, audio, probing | stills still work; frames can be encoded elsewhere |
| `Pillow` (pip) | contact sheets, supersample, QA contrast | contact sheet skipped with a warning |

## Token efficiency

- `SKILL.md` is the only file loaded by default (~220 lines).
- References are loaded on demand via the map in `SKILL.md`.
- Components and styles are code, not prose: link them instead of re-deriving them.
- `--json` / `--metadata` give machine-readable results so the agent does not have to parse logs.
