#!/usr/bin/env python
"""Build code2vid.skill — a zip of the skill folder for distribution.

Usage:
  python scripts/package_skill.py            # writes ./code2vid.skill
  python scripts/package_skill.py --out dist/code2vid.skill

The archive contains SKILL.md, references/, scripts/, assets/ and the docs an agent needs.
Tests, benchmarks and CI config are excluded to keep the package small.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INCLUDE = ["SKILL.md", "README.md", "CHANGELOG.md", "requirements.txt", "LICENSE", "SECURITY.md"]
INCLUDE_DIRS = ["references", "knowledge", "scripts", "assets", "presets"]
EXCLUDE_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


def iter_files() -> list[Path]:
    files: list[Path] = []
    for name in INCLUDE:
        p = ROOT / name
        if p.is_file():
            files.append(p)
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if any(part in EXCLUDE_NAMES for part in p.parts):
                continue
            if p.suffix in EXCLUDE_SUFFIXES:
                continue
            files.append(p)
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build code2vid.skill")
    ap.add_argument("--out", default=str(ROOT / "code2vid.skill"), help="output zip path")
    args = ap.parse_args(argv)

    out = Path(args.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    files = iter_files()
    if not files:
        print("[package] ERROR: nothing to package", file=sys.stderr)
        return 1

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            arc = Path("code2vid") / p.relative_to(ROOT)
            z.write(p, arc.as_posix())

    size_kb = out.stat().st_size / 1024
    print(f"[package] {out}  ({len(files)} files, {size_kb:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
