#!/usr/bin/env python3
"""Sanity-check the stored result files and the results the report cites. Standard library only."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {"task", "model", "tools", "outcome", "quality", "success", "turns", "calls", "errors",
            "peak_prompt_tokens", "runtime_seconds", "checks", "transcript"}


def main() -> int:
    errors = []
    files = sorted((ROOT / "results").glob("*.json"))
    if not files:
        errors.append("results/ has no JSON files")
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            errors.append(f"{path.name}: invalid JSON ({error})")
            continue
        rows = data.get("results") or []
        if not rows:
            errors.append(f"{path.name}: no results")
        for row in rows:
            if missing := REQUIRED - set(row):
                errors.append(f"{path.name}: {row.get('task')} is missing {sorted(missing)}")
            elif not 0 <= row["quality"] <= 1 or row["success"] != all(row["checks"].values()):
                errors.append(f"{path.name}: {row['task']} has inconsistent quality/success")
    for doc in ROOT.glob("*.md"):
        for name in re.findall(r"results/([\w.+-]+\.json)", doc.read_text(encoding="utf-8")):
            if not (ROOT / "results" / name).exists():
                errors.append(f"{doc.name} cites missing results/{name}")
    for line in errors:
        print("ERROR", line)
    print(f"checked {len(files)} result files")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
