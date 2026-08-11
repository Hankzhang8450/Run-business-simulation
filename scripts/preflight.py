#!/usr/bin/env python3
"""Read-only preflight for an AI-Monopoly-style business simulation project."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


MARKERS = (
    "engine/rules.md",
    "world/timeline.md",
    "personas/params.json",
    "schemas/decision.schema.json",
)

ENGINES = (
    "engine/simulate_v23_single_path.py",
    "engine/simulate_v22_combo.py",
    "engine/simulate_v2.py",
    "engine/simulate.py",
)


def find_root(start: Path) -> Path | None:
    here = start.resolve()
    candidates = (here, *here.parents)
    for candidate in candidates:
        if sum((candidate / marker).exists() for marker in MARKERS) >= 3:
            return candidate
    return None


def years_in(directory: Path) -> list[int]:
    if not directory.is_dir():
        return []
    years = []
    for path in directory.glob("*.json"):
        if re.fullmatch(r"\d{4}\.json", path.name):
            years.append(int(path.stem))
    return sorted(years)


def report_meta(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "unreadable"
    fields = []
    for key in ("engine", "seed", "rng_mode", "single_economic_path", "model"):
        if key in data:
            fields.append(f"{key}={data[key]}")
    return ", ".join(fields) if fields else "metadata-missing"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="Project root or a directory inside it")
    args = parser.parse_args()

    root = find_root(Path(args.root))
    if root is None:
        print("FAIL: no compatible project root found")
        return 1

    print(f"ROOT: {root}")
    print("MARKERS:")
    for marker in MARKERS:
        print(f"  {'OK' if (root / marker).exists() else 'MISSING'} {marker}")

    print("ENGINES:")
    for engine in ENGINES:
        path = root / engine
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        supports_checkpoint = "checkpoint-in" in text or "checkpoint_in" in text
        print(f"  {engine} checkpoint={'yes' if supports_checkpoint else 'no'}")

    print("DECISION_BRANCHES:")
    engine_dir = root / "engine"
    for directory in sorted(engine_dir.glob("decisions*")):
        if not directory.is_dir() or directory.name.startswith("decisions_") and directory.name.endswith("archive"):
            continue
        years = years_in(directory)
        if years:
            print(f"  {directory.relative_to(root)} years={years[0]}-{years[-1]} count={len(years)}")

    output = root / "engine/output"
    checkpoints = sorted(output.glob("checkpoint*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    reports = sorted(output.glob("report*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    print("LATEST_CHECKPOINTS:")
    for path in checkpoints[:5]:
        print(f"  {path.relative_to(root)} [{report_meta(path)}]")
    print("LATEST_REPORTS:")
    for path in reports[:5]:
        print(f"  {path.relative_to(root)} [{report_meta(path)}]")

    blockers = []
    v23 = root / "engine/simulate_v23_single_path.py"
    if v23.exists():
        text = v23.read_text(encoding="utf-8", errors="replace")
        if "checkpoint-in" not in text and "checkpoint_in" not in text:
            blockers.append("v2.3 single-path runner has no checkpoint input; it cannot safely continue 2001 from 2000")
    rivals = root / "world/rivals_v2.json"
    if rivals.exists():
        years = [int(y) for y in re.findall(r'"(20\d{2})"\s*:', rivals.read_text(encoding="utf-8", errors="replace"))]
        if years:
            print(f"RIVALS_DATA: detected years {min(years)}-{max(years)}")
    print("BLOCKERS:")
    if blockers:
        for blocker in blockers:
            print(f"  BLOCKED {blocker}")
    else:
        print("  none detected by static preflight")

    print("NOTE: preflight reports evidence; it does not choose the canonical branch.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
